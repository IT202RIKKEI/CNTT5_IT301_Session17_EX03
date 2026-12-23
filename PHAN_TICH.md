# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem suất chiếu (menu phụ `1` / `2`)** | `sub_choice: str` (`"1"` theo giờ, `"2"` theo ghế) | Từng dòng `<MÃ> \| <HH:MM> \| <Tên phim> \| <k> ghế trống` (0 ghế in `Hết vé`) và cuối cùng `(xếp xong sau <k> lượt)` | • **Bẫy 1** (cùng khóa, ví dụ `S1` và `S5` cùng `42` ghế): `S1` đứng trước `S5`.<br>• **Bẫy 2**: lịch đã xếp chạy `1` lượt; lệch 1 cặp kề nhau chạy `2` lượt.<br>• **Bẫy 5**: không làm đổi thứ tự `shows` gốc.<br>• Menu phụ sai: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| **2. Thêm suất chiếu** | `code: str`, `film: str`, `time_text: str`, `seats_text: str` | `Đã thêm suất <MÃ>` | • Mã rỗng hoặc trùng (không phân biệt hoa thường): `Lỗi: Mã suất trống hoặc đã có: <MÃ>`<br>• Tên phim rỗng: `Lỗi: Tên phim không được để trống`<br>• **Bẫy 3** (giờ `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ, rỗng): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>• Ghế ngoài `[0, 200]` hoặc không phải số nguyên: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| **3. Đặt vé** | `code: str`, `qty_text: str` | `Đặt vé thành công. Còn <k> ghế` | • **Bẫy 4** (mã không tồn tại): `Lỗi: Không có suất <MÃ>`<br>• **Bẫy 4** (đặt `0`, `11`, chữ): `Lỗi: Số vé phải từ 1 đến 10`<br>• **Bẫy 4** (đặt vượt số ghế còn lại hoặc suất hết vé): `Lỗi: Suất <MÃ> chỉ còn <k> ghế` (không đổi số ghế) |
| **4. Thoát** | `choice = "4"` (`str`) | `Tạm biệt!` | Kết thúc vòng lặp menu. |
| **Chọn sai menu chính** | `choice` khác `"1"`–`"4"` | *(Không hợp lệ)* | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. **Khởi tạo:** gọi `shows = make_shows()` tạo 5 suất mẫu.
2. **Vòng lặp chính (`while True`):**
   - Gọi `show_menu()`, đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - Bọc xử lý trong `try ... except ValueError`:
     - Nếu `choice == "1"`:
       - In menu phụ (`1. Theo giờ chiếu`, `2. Theo ghế trống`), đọc `sub_choice`.
       - `sub_choice == "1"` → gọi `sort_shows(shows, "gio")`, in danh sách và số lượt.
       - `sub_choice == "2"` → gọi `sort_shows(shows, "ghe")`, in danh sách và số lượt.
       - Khác → in `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`
     - Nếu `choice == "2"`: nhập mã suất, tên phim, giờ, số ghế → gọi `add_show(...)` → in `Đã thêm suất <MÃ>`.
     - Nếu `choice == "3"`: nhập mã suất, số vé → gọi `book(...)` → in `Đặt vé thành công. Còn <k> ghế`.
     - Nếu `choice == "4"`: in `Tạm biệt!` rồi `break`.
     - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`
   - Nếu có `ValueError`: in `Lỗi: <thông báo>`, giữ nguyên `shows` và quay lại menu.

## 3. Hàm so sánh cho hai cách xếp

Hàm `_comes_before(show_a, show_b, mode)` trả về `True` khi `show_a` cần đứng trước `show_b`:

- **Theo giờ chiếu (`mode == "gio"`):** `(show_a[2], show_a[0]) < (show_b[2], show_b[0])`
  - Ưu tiên giờ chiếu tăng dần (`HH:MM` so sánh chuỗi đúng thứ tự thời gian).
  - Nếu cùng giờ thì mã suất nhỏ hơn đứng trước.
- **Theo ghế trống (`mode == "ghe"`):** `(-show_a[3], show_a[0]) < (-show_b[3], show_b[0])`
  - Ưu tiên số ghế trống giảm dần (ghế càng nhiều thì `-số_ghế` càng nhỏ).
  - Nếu cùng số ghế thì mã suất nhỏ hơn đứng trước (ví dụ `S1` và `S5` cùng `42` ghế → `S1` trước).

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước (`sort_shows`)
1. Sao chép `shows` thành list mới `result` để không sửa lịch gốc.
2. Đặt `n = len(result)` và `passes = 0`.
3. Lặp `i` từ `0` đến `n - 2`:
   - Tăng `passes += 1`, đặt lại cờ `swapped = False`.
   - Lặp `j` từ `0` đến `n - 2 - i`:
     - Nếu `_comes_before(result[j + 1], result[j], mode)` là `True`: hoán đổi `result[j]` và `result[j + 1]`, đặt `swapped = True`.
   - Nếu `not swapped`: thoát vòng lặp ngoài (`break`).
4. Trả về `(result, passes)`.

### Lưu đồ
```text
[Bắt đầu sort_shows(shows, mode)]
          │
          ▼
  Tạo bản chép result, passes = 0, i = 0
          │
          ▼
     i < n - 1 ? ──Không──▶ [Trả về (result, passes)]
          │ Có
          ▼
  passes += 1, swapped = False, j = 0
          │
          ▼
    j < n - 1 - i ? ──Không──▶ swapped == False? ──Có──▶ [Trả về (result, passes)]
          │ Có                        │ Không
          ▼                           ▼
  result[j+1] đứng trước result[j]?  i += 1 (quay lại vòng i)
     │ Có            │ Không
     ▼               │
  Đổi chỗ;           │
  swapped = True     │
     └──────┬────────┘
            ▼
         j += 1 (quay lại vòng j)