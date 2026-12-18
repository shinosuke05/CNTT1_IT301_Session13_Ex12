"""Quản lý lượt dùng mã khuyến mãi Xanh SM (đếm lượt và chặn dùng lại)."""


def normalize(text):
    """Chuẩn hóa mã khách hàng hoặc mã khuyến mãi: bỏ khoảng trắng hai đầu, đổi in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # dict lưu số lượt còn lại của từng mã: code -> remaining_uses (tra cứu/cập nhật O(1) trung bình)
        self._remaining = {}
        # set lưu các cặp tuple (customer, code) đã dùng thành công (kiểm tra trùng O(1) trung bình)
        self._used = set()

    def add_code(self, code, max_uses):
        norm_code = normalize(code)
        # Kiểm tra mã đã tồn tại trước hay số lượt hợp lệ
        if norm_code in self._remaining:
            return f"Mã đã tồn tại: {norm_code}"
        if max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[norm_code] = max_uses
        return f"Đã thêm mã {norm_code} ({max_uses} lượt)"

    def use(self, customer, code):
        norm_customer = normalize(customer)
        norm_code = normalize(code)

        # Kiểm tra đúng thứ tự: 1. Tồn tại -> 2. Đã dùng -> 3. Còn lượt
        if norm_code not in self._remaining:
            return f"Mã không tồn tại: {norm_code}"

        pair = (norm_customer, norm_code)
        if pair in self._used:
            return f"{norm_customer} đã dùng mã {norm_code}"

        if self._remaining[norm_code] <= 0:
            return f"Mã {norm_code} đã hết lượt"

        # Áp dụng thành công: đồng thời trừ 1 lượt và ghi nhận cặp (khách, mã)
        self._remaining[norm_code] -= 1
        self._used.add(pair)
        return f"Áp dụng {norm_code} cho {norm_customer} (còn {self._remaining[norm_code]} lượt)"

    def remaining(self, code):
        norm_code = normalize(code)
        # Tra cứu O(1) trung bình; trả -1 nếu mã không tồn tại
        return self._remaining.get(norm_code, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code(" xanh50", 9))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001 ", "xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH001", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
    