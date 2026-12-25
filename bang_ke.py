"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    # Kiểm tra theo thứ tự để luôn báo lỗi đầu tiên.
    office_text = office_text.strip()
    error = f"Bưu cục phải từ 1 đến {len(offices)}"
    if not office_text.isdecimal():
        raise ValueError(error)
    try:
        number = int(office_text)
    except ValueError:
        raise ValueError(error) from None
    if not 1 <= number <= len(offices):
        raise ValueError(error)

    code = code.strip().upper()
    if len(code) != 6 or not code.startswith("VP") or not code[2:].isascii() or not code[2:].isdigit():
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code.upper() == code:
                raise ValueError(f"Mã bưu phẩm đã có: {code}")

    time = check_time(time_text)
    name, parcels = offices[number - 1]
    if parcels and time < parcels[-1][0]:
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({parcels[-1][0]})")
    parcels.append((time, code))
    return code, name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    rows = []
    i = j = comparisons = 0
    while i < len(left) and j < len(right):
        # Chỉ so giờ. Khi bằng nhau, bưu cục đã trộn vào bên trái được ưu tiên.
        comparisons += 1
        if left[i][0] <= right[j][0]:
            rows.append(left[i])
            i += 1
        else:
            rows.append(right[j])
            j += 1

    # Một bên đã hết, chép phần còn lại mà không cần so giờ.
    rows.extend(left[i:])
    rows.extend(right[j:])
    return rows, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    rows = []
    total = 0
    for _, parcels in offices:
        rows, count = merge_two(rows, parcels)
        total += count
    return rows, total


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start = check_time(start_text)
    end = check_time(end_text)
    if start > end:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    return [row for row in rows if start <= row[0] <= end]
