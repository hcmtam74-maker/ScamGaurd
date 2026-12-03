from dataclasses import asdict, dataclass
from urllib.parse import urlparse
import re
import os
from .webcheck import fetch_page, inspect_html
from .intel import reputation, domain_age

@dataclass
class ScanResult:
    kind: str
    level: str
    score: int
    reasons: list[str]
    advice: str

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly"}
SENSITIVE = ["otp", "mã xác minh", "ma xac minh", "mật khẩu", "mat khau", "password", "pin code"]
URGENCY = ["khẩn cấp", "khan cap", "ngay lập tức", "ngay lap tuc", "khóa tài khoản", "khoa tai khoan", "24 giờ", "24 gio", "urgent", "suspended"]
PAYMENT = ["chuyển tiền", "chuyen tien", "đóng phí", "dong phi", "phí giao hàng", "phi giao hang", "transfer money", "payment required"]

def _result(kind: str, points: int, reasons: list[str]) -> ScanResult:
    score = max(0, min(points, 100))
    level = "HIGH" if score >= 60 else "REVIEW" if score >= 25 else "LOW"
    advice = {
        "HIGH": "Không mở liên kết, không chuyển tiền và không cung cấp OTP. Xác minh qua kênh chính thức.",
        "REVIEW": "Kiểm tra người gửi và tên miền qua kênh chính thức trước khi tương tác.",
        "LOW": "Chưa phát hiện dấu hiệu rõ ràng; điều này không bảo đảm nội dung an toàn.",
    }[level]
    return ScanResult(kind, level, score, reasons, advice)

def scan_sms(text: str) -> ScanResult:
    s = text.lower()
    points, reasons = 0, []
    if any(term in s for term in SENSITIVE):
        points += 40; reasons.append("Đề cập mã xác minh hoặc thông tin đăng nhập")
    if any(term in s for term in URGENCY):
        points += 25; reasons.append("Tạo áp lực thời gian hoặc đe dọa")
    if any(term in s for term in PAYMENT):
        points += 25; reasons.append("Yêu cầu thanh toán hoặc chuyển tiền")
    if re.search(r"https?://|www\.", text, re.I):
        points += 15; reasons.append("Có đường dẫn cần kiểm tra riêng")
    if not reasons:
        reasons.append("Chưa thấy dấu hiệu rõ ràng trong bộ quy tắc cơ bản")
    return _result("SMS", points, reasons)

def scan_url(text: str) -> ScanResult:
    raw = text.strip()
    normalized = raw if "://" in raw else "https://" + raw
    try:
        uri = urlparse(normalized)
        host = (uri.hostname or "").lower().rstrip(".")
        port = uri.port
    except ValueError:
        host, uri, port = "", None, None
    if (not host or "." not in host or uri is None or uri.scheme not in ("http", "https")
            or uri.username is not None or uri.password is not None):
        return ScanResult("URL", "INVALID", 0,
            ["URL không hợp lệ hoặc chứa thông tin đăng nhập trong địa chỉ"],
            "Không mở liên kết này.")
    points, reasons = 0, []
    if uri.scheme == "http":
        points += 25; reasons.append("Không sử dụng HTTPS")
    if any(host == item or host.endswith("." + item) for item in SHORTENERS):
        points += 25; reasons.append("Liên kết rút gọn che giấu đích đến")
    if host.startswith("xn--") or ".xn--" in host:
        points += 30; reasons.append("Tên miền mã hóa Punycode cần kiểm tra")
    if re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", host):
        points += 35; reasons.append("Sử dụng địa chỉ IP thay vì tên miền")
    if host.count("-") >= 3:
        points += 20; reasons.append("Tên miền chứa nhiều dấu gạch nối")
    if any(word in host for word in ("verify", "login", "secure", "update-account")) and host.count(".") >= 2:
        points += 20; reasons.append("Tên miền phụ có từ khóa đăng nhập/xác minh")
    if uri.query:
        reasons.append('URL có tham số; có thể chứa dữ liệu riêng tư hoặc thay đổi nội dung.')
        if os.getenv('SCAMGUARD_FULL_QUERY') != '1': points = max(points,25)
    if os.getenv('SCAMGUARD_GSB_KEY'):
        lookup = normalized if os.getenv('SCAMGUARD_FULL_QUERY')=='1' else uri._replace(query='',fragment='').geturl()
        extra, note = reputation(lookup); points += extra; reasons.append(note)
    else: reasons.append('Safe Browsing chưa cấu hình API key.')
    if os.getenv("SCAMGUARD_CONTENT_SCAN") == "1":
        try:
            final_url, html = fetch_page(normalized)
            if urlparse(final_url).hostname != host:
                reasons.append('URL chuyển hướng sang host khác; đã phân tích đích cuối.')
                if os.getenv('SCAMGUARD_GSB_KEY'):
                    dest = urlparse(final_url)
                    extra, note = reputation(final_url if os.getenv('SCAMGUARD_FULL_QUERY')=='1' else dest._replace(query='',fragment='').geturl()); points += extra; reasons.append(note)
            extra, note = domain_age(final_url); points += extra; reasons.append(note)
            extra, evidence = inspect_html(html, final_url)
            points += extra; reasons.extend(evidence)
            reasons.append("Đã kiểm tra HTML và JavaScript tĩnh; không thực thi JavaScript. " + ("Cho phép gửi tham số truy vấn." if os.getenv("SCAMGUARD_FULL_QUERY")=="1" else "Không gửi tham số truy vấn."))
        except Exception:
            reasons.append("Không kiểm tra được nội dung đích; kết quả chỉ dựa trên cấu trúc URL.")
            points = max(points, 25)
    else:
        reasons.append("Chưa bật kiểm tra nội dung đích; kết quả chỉ dựa trên cấu trúc URL.")
    return _result("URL", points, reasons)
