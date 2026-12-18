# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code` | `code: str`, `max_uses: int` | `"Đã thêm mã {CODE} ({max_uses} lượt)"` | - Mã đã tồn tại (kể cả khác hoa thường/khoảng trắng): `"Mã đã tồn tại: {CODE}"` (không ghi đè số lượt)<br>- `max_uses < 1`: `"Số lượt không hợp lệ: {max_uses}"` |
| `use` | `customer: str`, `code: str` | `"Áp dụng {CODE} cho {CUSTOMER} (còn {k} lượt)"` | - Mã chưa thêm: `"Mã không tồn tại: {CODE}"`<br>- Khách đã dùng mã này (kể cả khác hoa thường/khoảng trắng): `"{CUSTOMER} đã dùng mã {CODE}"`<br>- Mã hết lượt (`remaining == 0`): `"Mã {CODE} đã hết lượt"` |
| `remaining` | `code: str` | `int` (số lượt còn lại `>= 0`) | - Mã không tồn tại: `-1` |

## 2. Chạy tay use của kịch bản

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
|---|---|---|---|
| `use("KH001", "XANH50")` | `1` | `{('KH001', 'XANH50')}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001 ", "xanh50")` | `1` | `{('KH001', 'XANH50')}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Mã XANH50 đã hết lượt` |
| `use("KH001", "TET2026")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Mã không tồn tại: TET2026` |
| `remaining("XANH50")`, `remaining("TET2026")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Còn lại: 0 -1` |

## 3. Thiết kế dữ liệu, khóa tuple
- **Dữ liệu cần lưu để đạt O(1) trung bình:**
  - `self._remaining = {}` (`dict`): ánh xạ `code -> số lượt còn lại`. Mọi thao tác kiểm tra mã tồn tại, đọc và trừ số lượt đều là **O(1) trung bình**.
  - `self._used = set()` (`set`): lưu các cặp `(customer, code)` đã áp dụng thành công. Phép kiểm tra `pair in self._used` và `self._used.add(pair)` đều là **O(1) trung bình**.
- **Vì sao cặp `(khách, mã)` là `tuple`?**
  - Phần tử của `set` (bảng băm) bắt buộc phải **bất biến (*immutable / hashable*)** để giá trị băm (`hash()`) không đổi trong suốt vòng đời nằm trong `set`.
  - `tuple` là kiểu dữ liệu bất biến nên dùng làm phần tử của `set` hợp lệ. Ngược lại, `list` (`[khách, mã]`) là kiểu thay đổi được (*mutable*) nên Python sẽ báo `TypeError: unhashable type: 'list'`.

## 4. Thứ tự kiểm tra
Thứ tự kiểm tra trong `use` quyết định **lý do từ chối** nào được ghi nhận khi một yêu cầu vi phạm nhiều điều kiện cùng lúc:
- Đúng đặc tả phải kiểm tra: **(1) mã tồn tại → (2) khách đã dùng mã → (3) mã còn lượt**.
- **Ví dụ khi đổi thứ tự "đã dùng" và "hết lượt":**
  - Giả sử mã `"A"` chỉ có `1` lượt.
  - `"KH1"` dùng `"A"` thành công → `"A"` còn `0` lượt, `self._used = {('KH1', 'A')}`.
  - Sau đó `"KH1"` tiếp tục gọi `use("KH1", "A")`:
    - **Thứ tự đúng:** kiểm tra `"đã dùng"` trước → trả về `"KH1 đã dùng mã A"`.
    - **Nếu đảo thứ tự:** kiểm tra `"hết lượt"` trước → trả về `"Mã A đã hết lượt"` (sai đặc tả).

## 5. Chi phí nếu dùng list
Nếu lưu danh sách khách đã dùng bằng `list` cho mỗi mã, trong kịch bản đợt Tết (**100.000** yêu cầu của **80.000** khách cho 1 mã **60.000** lượt):
- 60.000 yêu cầu đầu đều phải duyệt toàn bộ `list` khách đã dùng hiện có để kiểm tra trùng (`0 + 1 + 2 + ... + 59.999 ≈ 1,8 × 10^9` phép so sánh).
- 40.000 yêu cầu sau (tùy vị trí trúng/trượt trong `list` 60.000 phần tử) tốn thêm hàng trăm triệu đến hơn `2 × 10^9` phép so sánh nữa.
- Tổng cộng tốn khoảng **từ 2 tỷ đến hơn 4 tỷ phép so sánh** ($O(n^2)$), khiến chương trình chạy rất chậm và không thể đáp ứng giới hạn 2 giây.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add_code("XANH50", 2)` rồi `add_code(" xanh50", 9)` *(Bẫy 3 & 4)* | `"Mã đã tồn tại: XANH50"`, lượt còn `2` | `"Mã đã tồn tại: XANH50"`, lượt còn `2` |
| `add_code("SANBAY", 0)` *(Bẫy 4)* | `"Số lượt không hợp lệ: 0"` | `"Số lượt không hợp lệ: 0"` |
| `use("KH001", "XANH50")` rồi `use("kh001 ", "xanh50")` *(Bẫy 1 & 3)* | `"KH001 đã dùng mã XANH50"`, không trừ lượt | `"KH001 đã dùng mã XANH50"`, không trừ lượt |
| `use("KH001", "A")` và `use("KH001", "B")` *(Bẫy 1)* | Cả 2 đều `"Áp dụng ..."` thành công | Cả 2 đều `"Áp dụng ..."` thành công |
| Mã 1 lượt: `use("KH001", "A")` rồi `use("KH002", "A")` *(Bẫy 2)* | `"Mã A đã hết lượt"`, `remaining("A") == 0` | `"Mã A đã hết lượt"`, `remaining("A") == 0` |
| 100.000 yêu cầu, 80.000 khách, mã 60.000 lượt *(Bẫy 5)* | `< 2s`, đúng `60.000` lần áp dụng, lượt còn `0` | Pass `test_100000_luot` |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize` | $O(L)$ | $O(L)$ (tạo chuỗi mới sau `strip().upper()`) |
| `add_code` | $O(1)$ trung bình | $O(1)$ mỗi lần gọi ($O(m)$ tổng thể cho `self._remaining`) |
| `use` | $O(1)$ trung bình | $O(1)$ mỗi lần gọi ($O(u)$ tổng thể cho `self._used`) |
| `remaining` | $O(1)$ trung bình | $O(1)$ |
