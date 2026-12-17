# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `decode_v1(commands)` | `commands`: chuỗi `str` | Chuỗi lệnh đã lặp, ví dụ `2[L3[R]]D` -> `LRRRLRRRD` | `ValueError("Chuỗi lệnh không hợp lệ")` |
| `decode_v2(commands)` | `commands`: chuỗi `str` | Cùng kết quả với giải pháp 1 | `ValueError("Chuỗi lệnh không hợp lệ")` |
| `route_message(commands)` | `commands`: chuỗi `str` | Dạng `"số bước: chuỗi"`; hơn 12 bước thì hiện 12 ký tự đầu và `...` | `"Từ chối: Chuỗi lệnh không hợp lệ"` |

Dữ liệu sai gồm thiếu hoặc thừa ngoặc, số 0, số đứng sai chỗ, ký tự lạ, hoặc đầu vào không phải chuỗi.

## 2. Giải pháp 1

Ý tưởng:

Giải pháp 1 dùng một ngăn xếp để lưu nội dung từng cặp ngoặc. Khi gặp `[` thì tạo một khung mới; khi gặp `]` thì lấy chuỗi trong khung, nhân theo số lặp và nối về khung cha. Cách này không gọi đệ quy.

Minh họa trên ví dụ ở mục 1:

`2[L3[R]]D`

```text
2[             -> tạo khung 2
L              -> thêm L vào khung 2
3[R]           -> tạo khung 3, RRR, rồi nối LRRR
]              -> khung 2 trở thành LRRR
]              -> nối LRRRLRRR về ngoài
D              -> nối D
Kết quả: LRRRLRRRD
```

Mã giả:

```text
tạo stack với một khung rỗng
lưu number = ""
đọc từng ký tự:
  nếu là số: ghép vào number
  nếu là "[":
    kiểm tra number dương rồi thêm khung mới
  nếu là "]":
    kiểm tra cú pháp; lấy chuỗi con nhân number rồi nối khung cha
  nếu là L/R/U/D:
    number phải rỗng; thêm ký tự vào khung hiện tại
  nếu ký tự khác: báo chuỗi sai
cuối chuỗi: stack phải còn đúng một khung
```

## 3. Giải pháp 2

Ý tưởng:

Giải pháp 2 dùng hàm đệ quy để đọc từng phần trong ngoặc. Khi gặp số và `[` thì hàm gọi tiếp vào trong ngoặc. Sau khi gặp `]`, hàm nhân phần chuỗi con rồi quay về phần trước.

Minh họa trên ví dụ ở mục 1:

```text
đọc 2[     -> gọi hàm con
  đọc L    -> "L"
  đọc 3[R] -> gọi hàm con, đọc R và nhân thành "RRR"
             nối thành "LRRR"
đọc ]      -> nhân "LRRR" 2 lần
đọc D      -> nối thêm D
Kết quả: LRRRLRRRD
```

Mã giả:

```text
định nghĩa hàm đọc_group(khi ở trong ngoặc):
  đọc từng ký tự:
    nếu là số: đọc đủ số, kiểm tra số dương và dấu [
    gọi đọc_group cho phần trong ngoặc
    nhân chuỗi con và nối kết quả
    nếu là L/R/U/D: nối ký tự
    nếu gặp ] đúng lúc: trả kết quả
gọi đọc_group ở ngoài ngoặc
```

## 4. Đo thời gian và số thao tác

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 1.000 tầng `1[...]` | 0.001268 | Từ chối do giới hạn đệ quy | khoảng 4.001 lượt đọc/nối | gặp `RecursionError` |
| 2.000 tầng `1[...]` | 0.002897 | Từ chối do giới hạn đệ quy | khoảng 8.001 lượt đọc/nối | gặp `RecursionError` |
| 4.000 tầng `1[...]` | 0.005184 | Từ chối do giới hạn đệ quy | khoảng 16.001 lượt đọc/nối | gặp `RecursionError` |
| Chuỗi phẳng 100.000 ký tự | 0.284225 | 0.071772 | 100.000 ký tự + 100.000 lần nối tham chiếu | 100.000 ký tự + 100.000 lần nối tham chiếu |

Phiên bản Python và máy đo: Python 3.14.5; máy dùng Intel(R) Core(TM) i7-8750H, 6 nhân 12 luồng, Windows. Mỗi số đo là trung bình 3 lần chạy bằng `timeit`.

Số thao tác được đếm gần đúng theo một biến: mỗi ký tự được đọc một lần, mỗi dấu `]` hoặc lời gọi hàm con là một phép nối tham chiếu thêm.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | Khoảng `O(n + k)`, `n` là số ký tự đọc và `k` là tổng độ dài được tạo ra | Khoảng `O(n + k)`; có thể chậm/treo khi lồng quá sâu |
| Bộ nhớ phụ (Big-O) | `O(d + k)`, `d` là số tầng ngoặc | `O(d + k)` nhưng thêm bộ nhớ ngăn xếp đệ quy |
| Kết quả đo | Đọc sâu tới 4.000 tầng trong 2 giây | Không đọc được chuỗi sâu vì giới hạn đệ quy |
| Dễ đọc, dễ bảo trì | Dễ theo dõi bằng stack, ít hàm phụ | Đúng ý nghĩa ngoặc lồng nhưng khó gỡ lỗi hơn |
| Phù hợp với bối cảnh | Rất phù hợp vì yêu cầu chịu 3.000 tầng | Chỉ phù hợp chuỗi không quá sâu |

Giải pháp được chọn và lý do: chọn giải pháp 1 cho `route_message`. Số đo cho thấy giải pháp 1 chịu chuỗi 4.000 tầng, còn giải pháp 2 bị giới hạn đệ quy. Robot có thể nhận 3.000 tầng nên không thể dùng đệ quy trực tiếp.

## 6. Chạy tay

Cho chuỗi `2[L3[R]]D`.

| Ký tự | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| `2` | `number = "2"` | đọc số `2` |
| `[` | tạo khung 2 | gọi hàm đọc phần trong ngoặc |
| `L` | ghép `L` vào khung 2 | kết quả con là `"L"` |
| `3` | `number = "3"` | đọc số `3` |
| `[` | tạo khung 3 | gọi hàm con |
| `R` | ghép `R` vào khung 3 | hàm con trả `"R"` |
| `]` | khung 3 thành `"RRR"`, nối vào khung 2 | nhân `"R"` thành `"RRR"` |
| `]` | khung 2 thành `"LRRR"` rồi nhân thành `"LRRRLRRR"` | hàm ngoài nhân `"LRRR"` thành `"LRRRLRRR"` |
| `D` | ghép `D`, kết quả cuối `"LRRRLRRRD"` | ghép `D`, kết quả cuối `"LRRRLRRRD"` |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được: giải pháp 1 đã chạy ổn 4.000 tầng trong đo thử; giải pháp 2 không nên dùng cho chuỗi sâu vì bị giới hạn đệ quy.
