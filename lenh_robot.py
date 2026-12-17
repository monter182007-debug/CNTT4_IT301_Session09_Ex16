"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""

import sys


def decode_v1(commands):
    """Giải nén bằng ngăn xếp lặp, không dùng đệ quy."""
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")

    stack = [["", None]]
    number = ""
    i = 0

    while i < len(commands):
        char = commands[i]

        if "0" <= char <= "9":
            number = number + char
        elif char == "[":
            if number == "":
                raise ValueError("Chuỗi lệnh không hợp lệ")

            try:
                repeat = int(number)
            except ValueError:
                raise ValueError("Chuỗi lệnh không hợp lệ")
            if repeat == 0:
                raise ValueError("Chuỗi lệnh không hợp lệ")

            stack.append(["", repeat])
            number = ""
        elif char == "]":
            if number != "" or len(stack) == 1:
                raise ValueError("Chuỗi lệnh không hợp lệ")

            inner = stack[-1][0]
            repeat = stack[-1][1]
            stack.pop()
            stack[-1][0] = stack[-1][0] + inner * repeat
        elif char == "L" or char == "R" or char == "U" or char == "D":
            if number != "":
                raise ValueError("Chuỗi lệnh không hợp lệ")
            stack[-1][0] = stack[-1][0] + char
        else:
            raise ValueError("Chuỗi lệnh không hợp lệ")

        i = i + 1

    if number != "" or len(stack) != 1:
        raise ValueError("Chuỗi lệnh không hợp lệ")

    return stack[0][0]


def decode_v2(commands):
    """Giải nén bằng hàm đệ quy cho từng cặp ngoặc."""
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")

    index = 0

    def read_group(in_brackets):
        nonlocal index
        result = ""

        while index < len(commands):
            char = commands[index]

            if "0" <= char <= "9":
                number = ""
                while index < len(commands) and "0" <= commands[index] <= "9":
                    number = number + commands[index]
                    index = index + 1

                if index >= len(commands) or commands[index] != "[":
                    raise ValueError("Chuỗi lệnh không hợp lệ")

                try:
                    repeat = int(number)
                except ValueError:
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                if repeat == 0:
                    raise ValueError("Chuỗi lệnh không hợp lệ")

                index = index + 1
                inner = read_group(True)
                if index >= len(commands) or commands[index] != "]":
                    raise ValueError("Chuỗi lệnh không hợp lệ")
                index = index + 1
                result = result + inner * repeat
            elif char == "L" or char == "R" or char == "U" or char == "D":
                result = result + char
                index = index + 1
            elif char == "]":
                if in_brackets:
                    return result
                raise ValueError("Chuỗi lệnh không hợp lệ")
            else:
                raise ValueError("Chuỗi lệnh không hợp lệ")

        if in_brackets:
            raise ValueError("Chuỗi lệnh không hợp lệ")
        return result

    try:
        answer = read_group(False)
    except RecursionError:
        raise ValueError("Chuỗi lệnh không hợp lệ")

    if index != len(commands):
        raise ValueError("Chuỗi lệnh không hợp lệ")
    return answer


def route_message(commands):
    """Thông báo ngắn gọn cho bảng điều khiển, dùng giải pháp ngăn xếp."""
    try:
        answer = decode_v1(commands)
    except ValueError:
        return "Từ chối: Chuỗi lệnh không hợp lệ"

    step_count = len(answer)
    if step_count > 12:
        answer = answer[:12] + "..."

    return str(step_count) + " bước: " + answer


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
