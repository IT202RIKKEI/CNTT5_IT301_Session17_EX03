"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    clean = text.strip()
    if len(clean) != 5 or clean[2] != ":":
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")

    hour_str, minute_str = clean[:2], clean[3:]
    if not (hour_str.isascii() and hour_str.isdigit()
            and minute_str.isascii() and minute_str.isdigit()):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")

    hour, minute = int(hour_str), int(minute_str)
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")

    return clean


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    norm_code = code.strip().upper()
    for show in shows:
        if show[0].upper() == norm_code:
            return show
    raise ValueError(f"Không có suất {norm_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    norm_code = code.strip().upper()
    if not norm_code:
        raise ValueError(f"Mã suất trống hoặc đã có: {norm_code}")

    for show in shows:
        if show[0].upper() == norm_code:
            raise ValueError(f"Mã suất trống hoặc đã có: {norm_code}")

    clean_film = film.strip()
    if not clean_film:
        raise ValueError("Tên phim không được để trống")

    clean_time = check_time(time_text)

    try:
        seats = int(seats_text.strip())
    except (ValueError, AttributeError):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([norm_code, clean_film, clean_time, seats])
    return norm_code


def _comes_before(show_a, show_b, mode):
    """Trả về True nếu suất a phải đứng trước suất b theo mode."""
    if mode == "gio":
        # Giờ tăng dần; cùng giờ thì mã suất tăng dần
        return (show_a[2], show_a[0]) < (show_b[2], show_b[0])
    # mode == "ghe": ghế trống giảm dần; cùng ghế thì mã suất tăng dần
    return (-show_a[3], show_a[0]) < (-show_b[3], show_b[0])


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    result = [show[:] for show in shows]
    n = len(result)
    passes = 0

    for i in range(n - 1):
        passes += 1
        swapped = False
        for j in range(n - 1 - i):
            if _comes_before(result[j + 1], result[j], mode):
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break

    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)

    try:
        qty = int(qty_text.strip())
    except (ValueError, AttributeError):
        raise ValueError("Số vé phải từ 1 đến 10")

    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")

    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= qty
    return show[3]