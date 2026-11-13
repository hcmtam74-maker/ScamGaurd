"""Sinh bộ dữ liệu SMS tiếng Việt tổng hợp (synthetic) cho ScamGuard.

LƯU Ý QUAN TRỌNG
----------------
Môi trường phát triển không truy cập được kho SMS thật, và SMS thật chứa thông tin
cá nhân nên không thể công khai tuỳ tiện. Vì vậy dữ liệu huấn luyện được *sinh theo mẫu*
dựa trên các kịch bản lừa đảo SMS phổ biến tại Việt Nam. Hệ quả:

  * Mỗi "mẫu lõi" (core) có một `template_id`. Khi huấn luyện/đánh giá, ta tách tập
    theo template_id (GroupSplit) để tập test chỉ chứa các mẫu mô hình CHƯA từng thấy.
  * Ngoài ra có bộ test viết tay `sms_handwritten_test.csv` (không dùng để huấn luyện).
  * Khi có SMS thật (đã ẩn danh), hãy thêm vào cột text/label/category rồi huấn luyện lại.

Chạy:  python datasets/generate_dataset.py
"""
from __future__ import annotations

import csv
import random
import string
from pathlib import Path

SEED = 42
rng = random.Random(SEED)
OUT = Path(__file__).parent / "sms_dataset.csv"

# ---------------------------------------------------------------------------
# Từ điển thực thể
# ---------------------------------------------------------------------------
BANKS = [
    ("Vietcombank", "vietcombank", "vietcombank.com.vn"), ("VCB", "vcb", "vietcombank.com.vn"),
    ("BIDV", "bidv", "bidv.com.vn"), ("Techcombank", "techcombank", "techcombank.com.vn"),
    ("MB Bank", "mbbank", "mbbank.com.vn"), ("VietinBank", "vietinbank", "vietinbank.vn"),
    ("Agribank", "agribank", "agribank.com.vn"), ("ACB", "acb", "acb.com.vn"),
    ("TPBank", "tpbank", "tpb.vn"), ("Sacombank", "sacombank", "sacombank.com.vn"),
    ("VPBank", "vpbank", "vpbank.com.vn"), ("SHB", "shb", "shb.com.vn"),
]
SHIPPERS = [
    ("Viettel Post", "viettelpost", "viettelpost.vn"), ("GHTK", "ghtk", "ghtk.vn"),
    ("GHN", "ghn", "ghn.vn"), ("J&T Express", "jtexpress", "jtexpress.vn"),
    ("VNPost", "vnpost", "vnpost.vn"), ("Shopee Express", "spx", "spx.vn"),
    ("Ninja Van", "ninjavan", "ninjavan.co"), ("Best Express", "bestexpress", "best-inc.vn"),
]
BRANDS = [
    ("Shopee", "shopee", "shopee.vn"), ("Lazada", "lazada", "lazada.vn"),
    ("TikTok Shop", "tiktokshop", "tiktok.com"), ("Viettel", "viettel", "viettel.vn"),
    ("Vinaphone", "vinaphone", "vinaphone.com.vn"), ("MobiFone", "mobifone", "mobifone.vn"),
    ("VinFast", "vinfast", "vinfast.vn"), ("Honda Vietnam", "honda", "honda.com.vn"),
    ("Grab", "grab", "grab.com"), ("Momo", "momo", "momo.vn"),
]
PRIZES = ["iPhone 15 Pro Max", "xe SH 150i", "voucher 5.000.000đ", "phần thưởng 20.000.000đ",
          "1 chỉ vàng SJC", "xe máy Vision", "laptop Dell", "giải nhất 50.000.000đ", "Samsung Galaxy S24"]
AMOUNTS = ["500.000đ", "1.200.000đ", "2.500.000 VND", "3.000.000đ", "5.000.000đ", "10.000.000đ", "15.500.000 VND",
           "150.000đ", "89.000đ", "20.000.000đ", "350.000đ", "49.000đ", "8.900.000đ"]
SMALL_AMOUNTS = ["15.000đ", "22.000đ", "30.000đ", "45.000đ", "10.000đ", "19.000 VND", "35.000đ"]
TLDS_BAD = ["top", "xyz", "vip", "info", "cc", "icu", "site", "online", "club", "link", "click", "live"]
WORDS_BAD = ["xacthuc", "verify", "update", "mokhoa", "baomat", "support", "online", "login", "nhanqua", "cskh",
             "capnhat", "secure", "dichvu", "xacminh", "ho-tro", "khuyenmai"]
SHORTENERS = ["bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "t.ly", "s.id", "shorturl.at"]
DATES = ["hôm nay", "trước 17h", "trong 24h", "trước ngày 15/11", "ngay bây giờ", "trong 2 giờ tới", "trước 23:59 hôm nay", "trong vòng 12h"]
NAMES = ["Hùng", "Lan", "Minh", "Tuấn", "Hương", "Dũng", "Trang", "Nam", "Hà", "Phong"]
FAMILY = ["mẹ", "bố", "anh", "chị", "con", "em", "cô", "chú", "bác"]
PLACES = ["quận 1", "Cầu Giấy", "Đà Nẵng", "Thủ Đức", "Hải Phòng", "Cần Thơ", "Biên Hòa", "Huế"]


def rnd_code(n=6):
    return "".join(rng.choice(string.digits) for _ in range(n))


def rnd_phone():
    return rng.choice(["09", "03", "07", "08", "05"]) + rnd_code(8)


def rnd_acct():
    return rnd_code(rng.choice([9, 10, 12, 13]))


def rnd_tracking():
    return rng.choice(["VN", "GH", "JT", "SP", "KH"]) + rnd_code(rng.choice([9, 10]))


def bad_url(slug: str | None = None) -> str:
    """URL giả mạo: tên miền chứa thương hiệu + TLD lạ, hoặc link rút gọn, hoặc IP."""
    r = rng.random()
    scheme = rng.choice(["https://", "http://", "", ""])
    if r < 0.55 and slug:
        sep = rng.choice(["-", "", "-", "."])
        word = rng.choice(WORDS_BAD)
        dom = f"{slug}{sep}{word}.{rng.choice(TLDS_BAD)}" if sep != "." else f"{slug}.{word}.{rng.choice(TLDS_BAD)}"
        return scheme + dom + rng.choice(["", "", "/login", "/xacthuc", f"/{rnd_code(4)}"])
    if r < 0.85:
        return "https://" + rng.choice(SHORTENERS) + "/" + "".join(rng.choice(string.ascii_letters + string.digits) for _ in range(rng.choice([5, 6, 7])))
    if r < 0.93:
        return "http://" + ".".join(str(rng.randint(11, 220)) for _ in range(4)) + "/" + rng.choice(["vn", "bank", "pay"])
    return scheme + f"{rng.choice(['cskh','support','xacthuc','dichvu'])}{rng.randint(1,99)}-{slug or 'vn'}.{rng.choice(TLDS_BAD)}"


def good_url(official: str) -> str:
    return rng.choice(["https://", "", "https://www."]) + official + rng.choice(["", "", f"/{rnd_code(4)}"])


# ---------------------------------------------------------------------------
# Mẫu lõi. Mỗi mẫu là (id, text). Các slot dùng {bank} {BANK} {url} ...
# {url}: URL giả (scam) hoặc chính chủ (ham) tuỳ lớp.
# ---------------------------------------------------------------------------
SCAM_BANK = [
    "Tài khoản {bank} của quý khách bị khóa do đăng nhập bất thường. Vui lòng xác thực tại {url} để tránh bị khóa vĩnh viễn.",
    "[{BANK}] Phát hiện giao dịch {amount} bất thường từ thiết bị lạ. Nếu không phải bạn, truy cập {url} để hủy giao dịch ngay.",
    "Ứng dụng {bank} của bạn đã hết hạn. Cập nhật ngay tại {url} để tiếp tục sử dụng dịch vụ, nếu không tài khoản sẽ bị tạm ngưng.",
    "{bank} thông báo: tài khoản của quý khách đã bị hạn chế. Đăng nhập {url} hoặc gọi {phone} để mở khóa {when}.",
    "Quý khách có {n} điểm thưởng {bank} sắp hết hạn. Đổi quà tại {url} {when}.",
    "Theo quy định của NHNN, quý khách cần cập nhật sinh trắc học {when}, nếu không tài khoản {bank} sẽ bị khóa. Thực hiện tại {url}",
    "{BANK} cảnh báo: thẻ của bạn bị khóa tạm thời do nghi ngờ gian lận. Xác minh thông tin thẻ và mật khẩu tại {url}",
    "Tài khoản {bank} của bạn sẽ bị đóng {when} vì chưa xác minh danh tính. Bấm vào {url} để xác minh.",
    "{bank}: Hạn mức thẻ tín dụng của bạn được nâng lên {amount}. Kích hoạt tại {url} {when}.",
    "Internet Banking {bank} của quý khách hết hiệu lực. Vui lòng đăng nhập {url} và nhập lại mật khẩu để gia hạn.",
    "Quý khách vừa đăng ký dịch vụ thu phí {amount}/tháng. Nếu không đăng ký hãy hủy tại {url}.",
    "THONG BAO {BANK}: tai khoan cua ban co bien dong so du, xac nhan ngay {url} de bao ve tai san.",
]
SCAM_OTP = [
    "Vui lòng cung cấp mã OTP vừa nhận được để xác nhận giao dịch {amount}.",
    "Nhân viên {bank} cần xác minh, bạn hãy gửi lại mã OTP gồm 6 số cho chúng tôi để hủy lệnh chuyển tiền.",
    "Bạn sắp nhận được hoàn tiền {amount}. Đọc mã xác thực vừa gửi về điện thoại cho nhân viên để nhận tiền.",
    "Để hủy khoản vay nhầm {amount}, vui lòng gửi mã OTP vào số {phone} trong {when}.",
    "{bank}: Phát hiện truy cập lạ. Hãy phản hồi tin nhắn này kèm mã OTP và mật khẩu để chúng tôi khóa tài khoản giúp bạn.",
    "Mã xác minh đã gửi đến máy bạn. Hãy chia sẻ mã đó cho tổng đài viên để hoàn tất nâng cấp tài khoản.",
    "Quý khách vui lòng nhắn mã OTP theo cú pháp XN <mã OTP> gửi {phone} để nhận ưu đãi hoàn phí {amount}.",
    "Nhập mã OTP và mã PIN thẻ của bạn vào {url} để mở khóa tài khoản {bank} khẩn cấp.",
    "Giao dịch {amount} đang chờ duyệt. Cung cấp mã xác nhận gồm 6 chữ số để duyệt hoặc từ chối, tổng đài sẽ gọi cho bạn.",
    "Ban vui long doc ma OTP cho nhan vien ho tro de xac thuc tai khoan {bank}, neu khong se bi khoa {when}.",
]
SCAM_DELIVERY = [
    "{ship}: Kiện hàng {track} của bạn không thể giao do sai địa chỉ. Cập nhật địa chỉ tại {url} {when}, nếu không đơn sẽ bị hoàn.",
    "Bạn có đơn hàng chưa thanh toán phí vận chuyển {small}. Thanh toán tại {url} để nhận hàng.",
    "Gói hàng của bạn đang bị giữ tại kho. Vui lòng xác nhận thông tin nhận hàng: {url}",
    "{ship} thông báo: giao hàng thất bại lần 2. Đặt lại lịch giao tại {url} {when}.",
    "Đơn hàng {track} bị tạm giữ do thiếu phí hải quan {small}. Nộp phí tại {url} để được giao.",
    "Bưu phẩm quốc tế mang tên bạn đang chờ nhận. Đóng phí lưu kho {small} qua {url} {when}.",
    "{ship}: Shipper không liên lạc được. Xác nhận lại số điện thoại và địa chỉ tại {url}, quá hạn gói hàng sẽ bị hủy.",
    "Đơn {track} đã đến kho phân loại, vui lòng chọn lịch nhận hàng và thanh toán cước {small} tại {url}",
    "Ban co 1 buu kien chua nhan. Vui long cap nhat dia chi giao hang tai {url} {when}.",
]
SCAM_PRIZE = [
    "Chúc mừng! Số thuê bao {phone} đã trúng thưởng {prize} từ chương trình {brand}. Nhận thưởng tại {url} {when}.",
    "Bạn là khách hàng may mắn được chọn nhận voucher {amount} từ {brand}. Bấm {url} để nhận quà.",
    "CHÚC MỪNG bạn trúng giải nhất chương trình tri ân khách hàng. Liên hệ {phone}, đóng phí {small} để nhận giải {prize}.",
    "Bạn nhận được {amount} khi tham gia khảo sát {brand}. Đăng nhập {url} để rút tiền ngay.",
    "{brand} tặng bạn {prize} nhân dịp sinh nhật. Điền thông tin nhận quà và phí vận chuyển tại {url}",
    "Số may mắn của bạn trúng {prize}. Để nhận thưởng hãy chuyển phí xác nhận {small} vào STK {acct}.",
    "Quay số trúng thưởng {brand}: bạn trúng {amount}. Nhắn tên và CCCD về {phone} để nhận giải {when}.",
    "Ban da duoc chon nhan {prize} mien phi tu {brand}. Truy cap {url} {when} de nhan qua.",
    "Chương trình tri ân: hoàn tiền {amount} cho khách hàng thân thiết {brand}. Nhận tại {url}, chỉ còn {n} suất.",
]
SCAM_OTHER = [
    "Tôi là cán bộ công an {place}, bạn liên quan đến vụ án rửa tiền. Hãy chuyển tiền vào tài khoản an toàn {acct} để phục vụ điều tra.",
    "Vay tiền nhanh {amount} không thế chấp, lãi suất 0%, giải ngân trong 15 phút. Liên hệ Zalo {phone}. Đóng phí hồ sơ trước.",
    "Tuyển cộng tác viên làm việc tại nhà, thu nhập {amount}/ngày, chỉ cần like và share. Nhận việc liên hệ {phone}.",
    "{fam} ơi con đang cần gấp {amount}, {fam} chuyển vào số tài khoản {acct} giúp con với, lát con giải thích.",
    "Điện lực thông báo: bạn chưa thanh toán tiền điện, sẽ bị cắt điện trong 2 giờ. Liên hệ {phone} để thanh toán ngay.",
    "Thuê bao của bạn sẽ bị khóa 2 chiều sau 2 giờ do chưa chuẩn hóa thông tin. Truy cập {url} để xác thực.",
    "Bạn có lệnh triệu tập của Tòa án. Gọi ngay {phone} để tránh bị cưỡng chế, hoặc nộp phạt {amount} qua {url}.",
    "Đầu tư chứng khoán cam kết lợi nhuận 30%/tuần, vào nhóm {url} nhận mã giới thiệu từ chuyên gia.",
    "Tai khoan Zalo cua ban bi to cao vi pham. Xac nhan danh tinh tai {url} {when} de tranh bi khoa.",
    "Bảo hiểm xã hội thông báo bạn được hoàn tiền {amount}. Cung cấp số CCCD và STK qua {url} để nhận.",
    "Cơ quan thuế yêu cầu bạn nộp phạt {amount} do khai báo chậm. Chuyển khoản vào {acct} {when} để không bị khởi tố.",
]

# --- Ham: tin nhắn bình thường, gồm nhiều "ca khó" (có từ khoá giống lừa đảo nhưng hợp lệ) ---
HAM_OTP = [
    "{BANK}: Mã OTP của quý khách là {code}. Mã có hiệu lực trong 5 phút. Tuyệt đối không chia sẻ mã này cho bất kỳ ai.",
    "{code} là mã xác minh {brand} của bạn. Không chia sẻ mã này với người khác.",
    "Mã xác thực giao dịch {amount} tại {brand}: {code}. Nếu không phải bạn thực hiện, vui lòng gọi {tong_dai}.",
    "{BANK} khuyến cáo: không cung cấp OTP, mật khẩu cho bất kỳ ai kể cả nhân viên ngân hàng. Mọi thông tin xin liên hệ {tong_dai}.",
    "Ma OTP dang nhap {brand} cua ban la {code}, het han sau 3 phut. Khong gui ma cho nguoi la.",
    "Cảnh báo lừa đảo: ngân hàng không bao giờ yêu cầu bạn cung cấp mã OTP qua tin nhắn hay điện thoại. Nếu nhận được yêu cầu như vậy, hãy bỏ qua.",
]
HAM_BANK = [
    "TK {acct} +{amount} lúc {time}. Số dư: {amount}. ND: chuyen tien thue nha thang 11.",
    "TK {acct} -{amount} lúc {time}. Số dư: {amount}. ND: thanh toan hoa don dien.",
    "{BANK}: Quý khách đã thanh toán thành công {amount} cho dịch vụ internet. Chi tiết xem trong ứng dụng.",
    "{BANK}: Sao kê thẻ tín dụng kỳ này đã có. Hạn thanh toán ngày 25. Xem chi tiết trên ứng dụng chính thức {official}.",
    "Anh vừa chuyển khoản tiền học phí cho em rồi nhé, em kiểm tra tài khoản giúp anh.",
    "{BANK} thông báo bảo trì hệ thống từ 23h đến 1h sáng. Quý khách vui lòng thực hiện giao dịch trước hoặc sau thời gian này.",
    "Chi nhánh {BANK} {place} thông báo thay đổi giờ làm việc từ ngày 1/12: 8h - 16h30 các ngày trong tuần.",
]
HAM_DELIVERY = [
    "{ship}: Đơn hàng {track} của bạn sẽ được giao hôm nay. Shipper {name} - {phone} sẽ liên hệ bạn.",
    "Đơn hàng {track} đã được giao thành công. Cảm ơn bạn đã mua sắm cùng {brand}.",
    "{ship}: Bạn có đơn hàng đang trên đường giao, theo dõi tại {url_good}.",
    "Shipper đang ở dưới cổng nhà bạn, bạn xuống nhận hàng giúp mình nhé. Hàng COD {amount}.",
    "{brand}: Đơn hàng {track} đã được xác nhận và đang chuẩn bị. Xem trong mục Đơn mua của ứng dụng.",
]
HAM_PROMO = [
    "{brand}: Bạn có mã giảm {small} cho đơn từ 99.000đ. Hạn dùng đến {date_ok}. Mở ứng dụng để sử dụng.",
    "{brand} tri ân khách hàng: giảm 20% cho đơn hàng tiếp theo. Áp dụng đến hết ngày 30/11.",
    "Viettel: Gói cước MIMAX của bạn sẽ hết hạn ngày {date_ok}. Soạn GH gửi 191 để gia hạn. Chi tiết gọi 197.",
    "Viettel: Tài khoản chính của bạn còn {small}. Hạn sử dụng đến {date_ok}. Nạp thẻ để tiếp tục sử dụng.",
    "{brand}: Chúc mừng sinh nhật! Tặng bạn voucher {small}, dùng trong ứng dụng đến cuối tháng.",
    "EVN: Tiền điện tháng 10 của khách hàng là {amount}. Thanh toán qua ứng dụng EVNSPC hoặc Internet Banking trước ngày 20.",
    "Bệnh viện nhắc lịch hẹn khám của bạn vào {date_ok} lúc 8h30. Vui lòng mang theo CCCD và thẻ BHYT.",
]
HAM_CHAT = [
    "Tối nay đi ăn ở đâu mọi người ơi?",
    "Nhớ mua sữa với trứng trên đường về nhé.",
    "Mai họp lúc 9h phòng 302, nhớ mang laptop.",
    "Em gửi anh file báo cáo rồi nhé, anh xem giúp em.",
    "{fam} gọi con về ăn cơm, nay có món canh chua.",
    "Cuối tuần này đi {place} chơi không? Mình đặt khách sạn rồi.",
    "Chúc mừng sinh nhật {name} nhé! Chúc bạn tuổi mới thật nhiều niềm vui.",
    "Alo, mình đang trên đường đến, khoảng 10 phút nữa là tới.",
    "Trường thông báo học sinh nghỉ học ngày mai do mưa bão. Phụ huynh lưu ý.",
    "Anh ơi tháng này tiền trọ {amount} anh chuyển khoản giúp em vào số cũ nhé.",
    "Đừng quên hạn nộp bài tập vào thứ Sáu nha các bạn.",
    "Bạn nhớ giữ kín mật khẩu và OTP của mình, đừng gửi cho ai nhé. Hôm qua cô Lan bị lừa mất tiền đấy.",
    "Mình trúng thầu dự án rồi, tối nay đi ăn mừng nha cả team!",
    "Mẹ vừa gửi quà từ quê ra, nhận được thì nhắn mẹ biết nhé.",
    "Chủ nhật này họp phụ huynh lúc 8h, mời các bác đến đúng giờ.",
]

PREFIX = ["", "", "", "", "TB: ", "Thông báo: ", "Quan trọng: ", "KHẨN: "]
SUFFIX = ["", "", "", "", " Trân trọng.", " Cảm ơn.", " Xin cảm ơn quý khách.", " (Tin nhắn tự động)", " Liên hệ CSKH nếu cần hỗ trợ."]
CTA_SCAM = ["", "", "", " Nhanh tay kẻo lỡ!", " Không thực hiện sẽ bị khóa.", " Đây là thông báo cuối cùng.", " Chỉ còn ít thời gian."]


def fill(core: str, label: str) -> str:
    bank = rng.choice(BANKS)
    ship = rng.choice(SHIPPERS)
    brand = rng.choice(BRANDS)
    ctx_slug = None
    if "{bank}" in core or "{BANK}" in core:
        ctx_slug = bank[1]
    elif "{ship}" in core:
        ctx_slug = ship[1]
    elif "{brand}" in core:
        ctx_slug = brand[1]
    ctx_slug = ctx_slug or rng.choice([b[1] for b in BANKS + SHIPPERS + BRANDS])
    official = bank[2] if ctx_slug == bank[1] else (ship[2] if ctx_slug == ship[1] else brand[2])
    url = bad_url(ctx_slug) if label == "scam" else good_url(official)
    return core.format(
        bank=bank[0], BANK=bank[0].upper() if rng.random() < 0.5 else bank[0], ship=ship[0], brand=brand[0],
        url=url, url_good=good_url(ship[2]), official=official,
        amount=rng.choice(AMOUNTS), small=rng.choice(SMALL_AMOUNTS), prize=rng.choice(PRIZES),
        phone=rnd_phone(), acct=rnd_acct(), code=rnd_code(rng.choice([4, 6, 6, 6, 8])), track=rnd_tracking(),
        when=rng.choice(DATES), date_ok=rng.choice(["15/11", "30/11", "05/12", "20/11/2026"]),
        time=rng.choice(["09:12", "14:30", "20:45", "07:05", "22:18"]), n=rng.choice([1200, 2350, 5000, 850, 3, 10]),
        name=rng.choice(NAMES), fam=rng.choice(FAMILY), place=rng.choice(PLACES), tong_dai=rng.choice(["1900 545 413", "1800 1234", "1900 969 696"]),
    )


# ---------------------------------------------------------------------------
# Nhiễu: không dấu, viết hoa, lỗi gõ — mô phỏng SMS thực tế
# ---------------------------------------------------------------------------
def strip_accents(s: str) -> str:
    import unicodedata
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def add_noise(s: str, label: str) -> str:
    r = rng.random()
    if r < 0.45:
        s = strip_accents(s)
    if rng.random() < 0.08:
        s = s.upper()
    if rng.random() < 0.06:
        s = s.lower()
    if rng.random() < 0.12 and len(s) > 20:  # lỗi gõ: đổi chỗ 2 ký tự liền nhau
        i = rng.randrange(2, len(s) - 3)
        if s[i].isalpha() and s[i + 1].isalpha():
            s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    if label == "scam" and rng.random() < 0.05:  # né bộ lọc: tách chữ
        for w in ("OTP", "otp"):
            if w in s:
                s = s.replace(w, ".".join(w.replace(" ", "")[:4]) + w.replace(" ", "")[4:], 1)
                break
    if rng.random() < 0.05:
        s = s.replace(".", ". ", 1)
    return s.strip()


GROUPS = {
    ("scam", "bank"): SCAM_BANK, ("scam", "otp"): SCAM_OTP, ("scam", "delivery"): SCAM_DELIVERY,
    ("scam", "prize"): SCAM_PRIZE, ("scam", "other"): SCAM_OTHER,
    ("ham", "otp_legit"): HAM_OTP, ("ham", "bank_legit"): HAM_BANK, ("ham", "delivery_legit"): HAM_DELIVERY,
    ("ham", "promo_legit"): HAM_PROMO, ("ham", "chat"): HAM_CHAT,
}
# Số mẫu sinh ra cho mỗi mẫu lõi
PER_TEMPLATE = {("scam", "bank"): 45, ("scam", "otp"): 50, ("scam", "delivery"): 50, ("scam", "prize"): 50, ("scam", "other"): 45,
                ("ham", "otp_legit"): 55, ("ham", "bank_legit"): 55, ("ham", "delivery_legit"): 60, ("ham", "promo_legit"): 55,
                ("ham", "chat"): 30}


def main():
    rows, seen = [], set()
    for (label, cat), cores in GROUPS.items():
        for ti, core in enumerate(cores):
            tid = f"{label}-{cat}-{ti:02d}"
            made = 0
            attempts = 0
            while made < PER_TEMPLATE[(label, cat)] and attempts < 400:
                attempts += 1
                text = fill(core, label)
                if label == "scam" and rng.random() < 0.3:
                    text += rng.choice(CTA_SCAM)
                text = rng.choice(PREFIX) + text + rng.choice(SUFFIX) if label == "scam" or rng.random() < 0.3 else text
                text = add_noise(text, label)
                if text in seen:
                    continue
                seen.add(text)
                category = ("normal" if label == "ham" else {"bank": "bank_impersonation", "otp": "otp_request",
                            "delivery": "delivery_scam", "prize": "prize_scam", "other": "other_scam"}[cat])
                rows.append({"text": text, "label": label, "category": category, "template_id": tid, "source": "synthetic"})
                made += 1
    rng.shuffle(rows)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["text", "label", "category", "template_id", "source"])
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(f"Đã ghi {len(rows)} dòng -> {OUT}")
    print(Counter(r["category"] for r in rows))


if __name__ == "__main__":
    main()
