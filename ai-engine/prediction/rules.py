"""Bộ nhận diện từ khoá / mẫu câu đáng ngờ (Lớp 1 — chạy trên thiết bị / không cần mô hình).

Mỗi `Signal` là một mẫu câu (regex trên văn bản đã bỏ dấu, chữ thường) kèm:
  * category : nhóm lừa đảo mà tín hiệu hướng tới (hoặc 'generic' nếu chung chung)
  * weight   : mức tin cậy 0..1 — các tín hiệu được gộp bằng noisy-OR
  * reason   : lý do hiển thị cho người dùng (tiếng Việt)
  * negatable: nếu ngay trước cụm khớp có từ phủ định ("không", "đừng", "tuyệt đối không"...)
               thì tín hiệu bị loại — để tin nhắn *cảnh báo* "không chia sẻ OTP" không bị coi là lừa đảo
  * hard     : tín hiệu mạnh, không bị giảm điểm bởi ngữ cảnh "cảnh báo / hợp lệ"

Tất cả regex viết cho văn bản đã qua `preprocessing.text_cleaner.normalize` với URL đã được che
thành `urltoken`, số điện thoại -> `phonetoken`, số tiền -> `moneytoken`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Pattern

CATEGORIES = ["bank_impersonation", "otp_request", "delivery_scam", "prize_scam", "other_scam"]

CATEGORY_VI = {
    "normal": "Tin nhắn bình thường",
    "bank_impersonation": "Giả mạo ngân hàng",
    "otp_request": "Yêu cầu cung cấp OTP / mã xác thực",
    "delivery_scam": "Giả mạo giao hàng / bưu kiện",
    "prize_scam": "Trúng thưởng / nhận quà giả",
    "other_scam": "Lừa đảo khác (giả danh cơ quan, vay tiền, việc làm, người thân...)",
}

RECOMMENDATIONS = {
    "bank_impersonation": "Không bấm vào liên kết và không nhập mật khẩu/OTP. Hãy mở ứng dụng ngân hàng chính thức hoặc gọi tổng đài in trên mặt thẻ để kiểm tra.",
    "otp_request": "Tuyệt đối KHÔNG cung cấp mã OTP, mã PIN hay mật khẩu cho bất kỳ ai, kể cả người xưng là nhân viên ngân hàng. Hãy ngừng liên lạc và gọi tổng đài chính thức.",
    "delivery_scam": "Không bấm liên kết và không trả phí qua đường dẫn lạ. Hãy kiểm tra đơn hàng trong ứng dụng của sàn/đơn vị vận chuyển hoặc hỏi shipper quen.",
    "prize_scam": "Không có chương trình nào bắt bạn đóng phí hay nhập thông tin cá nhân để nhận thưởng. Hãy bỏ qua và xóa tin nhắn.",
    "other_scam": "Không chuyển tiền, không cung cấp CCCD/số tài khoản. Cơ quan chức năng không làm việc qua tin nhắn; hãy liên hệ trực tiếp người thân/cơ quan bằng số đã biết.",
    "normal": "Chưa phát hiện dấu hiệu lừa đảo. Vẫn nên cảnh giác với liên kết lạ.",
    "suspicious": "Tin nhắn có một số dấu hiệu đáng ngờ. Hãy xác minh với nguồn chính thức trước khi thực hiện bất kỳ yêu cầu nào.",
}


@dataclass(frozen=True)
class Signal:
    id: str
    category: str
    pattern: Pattern[str]
    weight: float
    reason: str
    negatable: bool = False
    hard: bool = False


def S(id_, category, pattern, weight, reason, negatable=False, hard=False) -> Signal:
    return Signal(id_, category, re.compile(pattern), weight, reason, negatable, hard)


# ---------------------------------------------------------------------------
# Danh sách tín hiệu
# ---------------------------------------------------------------------------
_OTP_WORDS = r"(?:otp|ma (?:xac (?:thuc|nhan|minh)|bao mat|giao dich|kich hoat)|ma pin|ma code|mat khau dung mot lan)"

SIGNALS: List[Signal] = [
    # ---------------- OTP / mã xác thực ----------------
    S("otp_ask", "otp_request",
      rf"\b(?:cung cap|gui(?: lai)?|doc|chia se|nhan tin|nhap|phan hoi|cho (?:em|toi|minh|chung toi|nhan vien) xin|xin|nhan ma)\b[^.!?]{{0,45}}\b{_OTP_WORDS}",
      0.9, "Yêu cầu bạn cung cấp / gửi lại mã OTP hoặc mã xác thực", negatable=True, hard=True),
    S("otp_ask_rev", "otp_request",
      rf"\b{_OTP_WORDS}[^.!?]{{0,45}}\b(?:cho (?:nhan vien|tong dai|chung toi|toi|em)|vao so|gui (?:vao|ve|cho)|de (?:huy|nhan tien|duyet|hoan tat|mo khoa))",
      0.75, "Mã OTP được yêu cầu chuyển cho người khác", negatable=True, hard=True),
    S("otp_syntax", "otp_request", r"cu phap\s+\w+\s*<?\s*ma otp|nhan ma otp theo cu phap", 0.85, "Yêu cầu nhắn mã OTP theo cú pháp", hard=True),
    S("otp_pw_pin", "otp_request",
      rf"(?:mat khau|password|ma pin)[^.!?]{{0,25}}(?:va|,|kem|cung)\s*(?:ma )?{_OTP_WORDS}|{_OTP_WORDS}[^.!?]{{0,25}}(?:va|,|kem|cung)\s*(?:mat khau|ma pin|password)",
      0.7, "Yêu cầu nhập cả mật khẩu / mã PIN và mã OTP", negatable=True),
    S("verify_code_share", "otp_request",
      r"(?:chia se|doc|cung cap|cho biet)[^.!?]{0,30}(?:ma|so) (?:do|nay|vua (?:gui|nhan)|duoc gui)[^.!?]{0,40}(?:nhan vien|tong dai|chung toi)",
      0.8, "Yêu cầu chia sẻ mã vừa nhận cho nhân viên/tổng đài", negatable=True, hard=True),

    # ---------------- Giả mạo ngân hàng ----------------
    S("acct_lock_threat", "bank_impersonation",
      r"(?:tai khoan|the|internet banking|ung dung|smart ?banking|digibank|the tin dung)(?! ?(?:zalo|facebook|fb|tiktok|instagram|sim))[^.!?]{0,60}(?:bi (?:khoa|han che|dong|tam ngung|vo hieu(?: hoa)?|dong bang|xoa|huy|ngung)|se (?:bi )?(?:khoa|dong|xoa|huy|ngung|vo hieu)|het han|het hieu luc|khoa (?:tam thoi|vinh vien|2 chieu))",
      0.5, "Dọa khóa/đóng/vô hiệu hóa tài khoản để gây hoảng sợ"),
    S("suspicious_txn", "bank_impersonation",
      r"(?:giao dich|dang nhap|truy cap)[^.!?]{0,30}(?:bat thuong|la\b|thiet bi (?:la|moi)|nghi ngo|gian lan)|thiet bi la|phat hien (?:giao dich|truy cap|dang nhap)|nghi ngo (?:gian lan|rua tien)",
      0.5, "Báo có giao dịch/đăng nhập bất thường để buộc bạn thao tác"),
    S("biometric", "bank_impersonation", r"sinh trac hoc|xac thuc (?:khuon mat|van tay)|nhnn|ngan hang nha nuoc", 0.4, "Viện dẫn quy định cập nhật sinh trắc học / NHNN"),
    S("points_expire", "bank_impersonation", r"(?:diem thuong|diem tich luy|diem)[^.!?]{0,40}(?:het han|sap het)|doi qua[^.!?]{0,20}urltoken", 0.5, "Dụ đổi điểm thưởng sắp hết hạn"),
    S("limit_upgrade", "bank_impersonation", r"(?:han muc|the tin dung)[^.!?]{0,40}(?:nang|tang|duoc nang)[^.!?]{0,40}(?:kich hoat|urltoken)|kich hoat[^.!?]{0,20}urltoken", 0.45, "Dụ nâng hạn mức / kích hoạt qua liên kết"),
    S("hidden_fee", "bank_impersonation", r"(?:dang ky|thu phi|dich vu)[^.!?]{0,40}/ ?thang[^.!?]{0,40}(?:huy|neu khong)", 0.45, "Báo đăng ký dịch vụ thu phí để dụ bạn bấm hủy"),
    S("enter_credentials", "bank_impersonation",
      r"(?:nhap|cap nhat|xac minh|xac thuc|dang nhap)[^.!?]{0,30}(?:mat khau|thong tin the|so the|thong tin tai khoan|cvv|danh tinh)",
      0.55, "Yêu cầu nhập mật khẩu / thông tin thẻ", negatable=True),

    # ---------------- Giao hàng / bưu kiện ----------------
    S("parcel_problem", "delivery_scam",
      r"(?:kien hang|goi hang|buu kien|buu pham|don hang|giao hang|hang hoa|don\b)[^.!?]{0,70}(?:khong (?:the )?giao|that bai|bi giu|tam giu|bi hoan|sai (?:dia chi|thong tin)|chua (?:thanh toan|nhan)|thieu phi|bi huy|dang cho|cho thanh toan|bi hoan tra)",
      0.5, "Báo sự cố gói hàng (giữ/hoàn/sai địa chỉ/chưa thanh toán) để dụ bấm liên kết"),
    S("parcel_fee", "delivery_scam",
      r"(?:phi|cuoc)\s*(?:van chuyen|hai quan|luu kho|giao lai|cod|xu ly)[^.!?]{0,40}|(?:thanh toan|nop|dong)[^.!?]{0,25}(?:phi|cuoc) (?:van chuyen|hai quan|luu kho|giao)",
      0.45, "Đòi nộp phí vận chuyển / hải quan / lưu kho"),
    S("parcel_action", "delivery_scam", r"cap nhat dia chi|dat lai lich giao|xac nhan thong tin nhan hang|chon lich nhan hang|xac nhan lai so dien thoai va dia chi|nhap lai dia chi", 0.5, "Yêu cầu cập nhật địa chỉ / lịch giao qua liên kết"),

    # ---------------- Trúng thưởng ----------------
    S("prize_win", "prize_scam", r"\btrung (?:thuong|giai|iphone|xe|vang|may man|\d+ ?(?:trieu|tr|ty))|(?:chuc mung|ban la)[^.!?]{0,40}(?:may man|trung thuong)|khach hang may man|so may man|duoc chon nhan", 0.4, "Thông báo trúng thưởng / được chọn nhận quà bất ngờ"),
    S("prize_claim", "prize_scam", r"(?:nhan|lay|rut|doi) (?:thuong|qua|giai|voucher|tien|uu dai)[^.!?]{0,40}(?:urltoken|phonetoken|\bphi\b|ngay)|de nhan (?:thuong|qua|giai|tien)", 0.4, "Dụ bấm liên kết/liên hệ để nhận thưởng"),
    S("prize_fee", "prize_scam", r"(?:phi|le phi|dong|nop)[^.!?]{0,20}(?:nhan (?:giai|thuong|qua)|xac nhan|xu ly|ho so|van chuyen qua)|dong phi[^.!?]{0,30}de nhan", 0.65, "Đòi đóng phí để nhận thưởng — dấu hiệu lừa đảo kinh điển", hard=True),
    S("survey_money", "prize_scam", r"khao sat[^.!?]{0,50}(?:nhan|tien|rut|thuong)|quay so[^.!?]{0,30}trung", 0.5, "Khảo sát / quay số 'nhận tiền' giả"),
    S("charity_refund", "prize_scam", r"hoan tien[^.!?]{0,40}(?:khach hang than thiet|tri an|urltoken)|quy tu thien|tri an khach hang[^.!?]{0,60}urltoken", 0.4, "Dụ nhận tiền hoàn / từ thiện qua liên kết"),
    S("send_id", "prize_scam", r"(?:nhan|gui)[^.!?]{0,20}(?:ten|cccd|cmnd|can cuoc)[^.!?]{0,20}(?:ve|vao|cho)", 0.5, "Yêu cầu gửi CCCD / thông tin cá nhân", negatable=True),

    # ---------------- Lừa đảo khác ----------------
    S("authority", "other_scam", r"cong an|vien kiem sat|toa an|lenh (?:bat|trieu tap)|trieu tap|co quan (?:thue|dieu tra)|cuc (?:thue|canh sat)|vu an|rua tien|ma tuy|cuong che|khoi to", 0.45, "Giả danh cơ quan chức năng (công an, tòa án, thuế...)"),
    S("safe_account", "other_scam", r"chuyen (?:tien|khoan)?[^.!?]{0,40}(?:tai khoan|stk)[^.!?]{0,20}(?:an toan|tam giu|dieu tra|kiem tra)|tai khoan (?:an toan|tam giu)|chung minh (?:trong sach|vo toi)", 0.9, "Yêu cầu chuyển tiền vào 'tài khoản an toàn / tạm giữ'", hard=True),
    S("pay_fine", "other_scam", r"(?:nop phat|nop phi phat|phat)[^.!?]{0,20}(?:moneytoken|\d+ ?(?:trieu|tr))[^.!?]{0,40}(?:chuyen khoan|urltoken|qua)|chuyen khoan[^.!?]{0,40}(?:khong bi khoi to|tranh (?:bi )?(?:cuong che|khoi to))", 0.7, "Dọa phạt/khởi tố và đòi chuyển khoản", hard=True),
    S("loan_scam", "other_scam", r"vay (?:tien|nhanh|von)[^.!?]{0,80}(?:khong (?:the chap|tham dinh|can the chap)|ly suat 0|giai ngan|chi can (?:cccd|cmnd)|trong \d+ phut)", 0.6, "Quảng cáo vay tiền 'không thế chấp, giải ngân nhanh'"),
    S("advance_fee", "other_scam", r"(?:dong|nop|ung|chuyen)[^.!?]{0,15}(?:phi|tien)[^.!?]{0,20}(?:truoc|ho so|bao hiem khoan vay|giai ngan|de (?:nhan|giai ngan|duoc))|ung tien truoc|dong phi truoc", 0.65, "Đòi nộp phí/ứng tiền trước — dấu hiệu lừa đảo ứng trước", hard=True),
    S("job_scam", "other_scam", r"tuyen (?:ctv|cong tac vien|nhan vien)[^.!?]{0,60}(?:tai nha|online|thu nhap)|lam (?:viec )?tai nha|thu nhap[^.!?]{0,30}/ ?ngay|like (?:va|,) share|lam nhiem vu|part ?time online|luong[^.!?]{0,20}/ ?ngay", 0.55, "Việc làm online 'thu nhập cao, chỉ cần like/share/làm nhiệm vụ'"),
    S("relative_money", "other_scam",
      r"(?:con|em|bo|me|anh|chi|ba)[^.!?]{0,15}(?:dang can gap|can gap|doi so|so moi|dien thoai (?:hong|mat)|dang dung so moi)[^.!?]{0,60}|chuyen (?:gap|ngay|giup)[^.!?]{0,30}(?:vao|toi)[^.!?]{0,20}(?:stk|tai khoan|so tai khoan)",
      0.4, "Giả danh người thân cần tiền gấp"),
    S("transfer_ask", "other_scam", r"chuyen (?:gap |ngay |khoan )?[^.!?]{0,30}(?:moneytoken|\d+ ?(?:trieu|tr)\b)[^.!?]{0,25}(?:vao|toi) (?:stk|tai khoan|so tai khoan)|chuyen (?:khoan )?vao (?:so )?(?:tai khoan|stk)[^.!?]{0,30}giup", 0.5, "Nhờ chuyển tiền gấp vào một số tài khoản"),
    S("utility_cut", "other_scam", r"(?:cat dien|cat nuoc|ngung cung cap dien|no tien dien)[^.!?]{0,60}(?:gio|phut|hom nay|ngay)|(?:chua thanh toan|no) tien (?:dien|nuoc)[^.!?]{0,60}(?:cat|ngung)", 0.65, "Dọa cắt điện/nước trong thời gian ngắn", hard=True),
    S("sim_lock", "other_scam", r"(?:thue bao|sim)[^.!?]{0,40}(?:bi khoa|khoa 2 chieu|se bi khoa|bi huy|chuan hoa|chua chuan hoa)|chuan hoa thong tin thue bao|xac thuc thue bao", 0.55, "Dọa khóa SIM / thuê bao để dụ xác thực"),
    S("invest_promise", "other_scam", r"cam ket (?:loi nhuan|lai|sinh loi)|loi nhuan[^.!?]{0,20}\d+ ?%[^.!?]{0,15}/ ?(?:ngay|tuan|thang)|nhom (?:zalo|telegram)[^.!?]{0,40}(?:chuyen gia|ma gioi thieu)|chung khoan[^.!?]{0,30}cam ket", 0.6, "Cam kết lợi nhuận cao bất thường (đầu tư lừa đảo)"),
    S("social_ban", "other_scam", r"(?:tai khoan|trang)\s*(?:zalo|facebook|fb|tiktok|instagram)[^.!?]{0,40}(?:bi (?:to cao|xoa|khoa|vi pham)|khang nghi|vi pham)|(?:to cao|khang nghi)[^.!?]{0,30}(?:vi pham|tai khoan)", 0.5, "Dọa khóa tài khoản mạng xã hội, dụ 'kháng nghị'"),
    S("bhxh_refund", "other_scam", r"(?:bao hiem xa hoi|bhxh|bhyt|co quan thue)[^.!?]{0,40}(?:hoan tien|duoc hoan|nop phat)|(?:cung cap|gui)[^.!?]{0,20}(?:cccd|cmnd|so can cuoc)[^.!?]{0,40}(?:stk|so tai khoan|nhan)", 0.55, "Giả danh BHXH/thuế để thu thập CCCD, số tài khoản"),
    S("call_now_gov", "other_scam", r"goi ngay[^.!?]{0,20}phonetoken[^.!?]{0,40}(?:tranh|neu khong|bi)", 0.45, "Dọa hậu quả nếu không gọi ngay vào số lạ"),

    # ---------------- Chung chung ----------------
    S("urgency", "generic", r"(?:trong (?:vong )?|truoc |sau )\d+ ?(?:h\b|gio|phut|ngay)|trong \d+h|ngay (?:bay gio|lap tuc|hom nay)|truoc ngay \d+/\d+|khan cap|thong bao cuoi cung|chi con (?:\d+|it)|nhanh tay|han chot|truoc 23:59", 0.2, "Tạo áp lực thời gian / khẩn cấp"),
    S("click_link", "generic", r"(?:bam|nhan|truy cap|click|nhap|vao|dang nhap|xac thuc|cap nhat|thanh toan|nhan thuong|xac minh|dat lai lich giao|huy giao dich|huy|doi qua|rut tien|xac nhan)[^.!?]{0,25}\b(?:tai |vao |qua |tai link |link )?urltoken", 0.3, "Yêu cầu bấm vào liên kết"),
    S("threat_penalty", "generic", r"(?:neu khong|neu ko|quá han|qua han)[^.!?]{0,40}(?:bi |se bi |se )(?:khoa|huy|hoan|dong|cat|phat|xoa|ngung|mat)|vinh vien", 0.3, "Đe dọa hậu quả nếu không làm theo"),
    S("ask_password", "generic", r"(?:cung cap|gui|nhap|cho biet|xac nhan)[^.!?]{0,25}(?:mat khau|password|so the|cvv|cccd)", 0.45, "Hỏi mật khẩu / số thẻ / CCCD", negatable=True),
]


# ---------------------------------------------------------------------------
# Ngữ cảnh GIẢM điểm (tin nhắn hợp lệ / cảnh báo)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LegitContext:
    id: str
    pattern: Pattern[str]
    reduction: float  # 0..1: tỉ lệ giảm điểm nếu không có tín hiệu "hard"
    reason: str


LEGIT_CONTEXTS: List[LegitContext] = [
    LegitContext("legit_otp", re.compile(
        r"(?:ma|otp)[^.!?]{0,40}(?:la|:)\s*(?:codetoken|\d{4,8})[^.!?]{0,80}(?:hieu luc|het han|khong (?:chia se|cung cap|gui)|tuyet doi)|"
        r"(?:codetoken|\d{4,8}) la ma[^.!?]{0,30}(?:xac|otp|dang nhap)|"
        r"ma (?:otp|xac thuc|xac minh|giao dich)[^.!?]{0,60}(?:codetoken|\d{4,8})[^.!?]{0,80}khong (?:chia se|cung cap|gui)"),
        0.9, "Tin nhắn mã OTP hợp lệ kèm lời nhắc không chia sẻ"),
    LegitContext("awareness", re.compile(
        r"khuyen cao|canh giac|giu kin|(?:dung|khong (?:nen|bao gio|duoc)|tuyet doi khong)[^.!?]{0,30}(?:chia se|cung cap|gui|bam|truy cap|tiet lo|yeu cau)|"
        r"(?:chac la|la|co the la|day la) lua dao|bo qua (?:tin nhan|yeu cau)|nghi ngo lua dao|ngan hang (?:khong bao gio|se khong)|tin nhan (?:dang ngo|lua dao)"),
        0.85, "Nội dung nhắc nhở / cảnh báo lừa đảo"),
    LegitContext("balance", re.compile(r"\btk\b[^.!?]{0,30}[+-]\s*(?:moneytoken|\d)|so du(?: tai khoan)?[^.!?]{0,15}:|nd:|(?:so du|tai khoan)[^.!?]{0,30}(?:vua )?(?:tang|giam) (?:moneytoken|\d)"),
                0.8, "Thông báo biến động số dư thông thường"),
    LegitContext("order_ok", re.compile(r"da (?:duoc )?giao (?:thanh cong|hang)|duoc giao hom nay|shipper[^.!?]{0,40}(?:phonetoken|lien he|duoi|cong)|dang tren duong giao|da duoc xac nhan va dang chuan bi|nhan hang tai (?:cua hang|bao ve)"),
                0.8, "Thông báo giao hàng thông thường"),
    LegitContext("telecom_ok", re.compile(r"(?:soan|nhan)\s+\w+(?: \w+)?\s+(?:gui|den)\s+(?:\d{3,4})\b|goi cuoc[^.!?]{0,40}het han|tai khoan chinh[^.!?]{0,20}con"),
                0.7, "Thông báo gia hạn gói cước / tài khoản nhà mạng với cú pháp chuẩn"),
    LegitContext("maintenance", re.compile(r"bao tri he thong|bao tri[^.!?]{0,40}(?:gio|ngay)|thay doi gio lam viec|lich (?:kham|hen|nghi)|nhac lich|lich nghi"),
                0.6, "Thông báo vận hành / lịch hẹn thông thường"),
]


# ---------------------------------------------------------------------------
# Thương hiệu để phát hiện giả mạo
# ---------------------------------------------------------------------------
BRAND_DOMAINS: Dict[str, Dict[str, object]] = {
    # slug khớp trong tên miền -> {thương hiệu, tên miền chính chủ (đăng ký), nhóm}
    "vietcombank": {"name": "Vietcombank", "domains": ["vietcombank.com.vn", "vietcombank.com"], "cat": "bank_impersonation"},
    "vcb": {"name": "Vietcombank", "domains": ["vietcombank.com.vn"], "cat": "bank_impersonation"},
    "bidv": {"name": "BIDV", "domains": ["bidv.com.vn"], "cat": "bank_impersonation"},
    "techcombank": {"name": "Techcombank", "domains": ["techcombank.com.vn", "techcombank.com"], "cat": "bank_impersonation"},
    "mbbank": {"name": "MB Bank", "domains": ["mbbank.com.vn"], "cat": "bank_impersonation"},
    "vietinbank": {"name": "VietinBank", "domains": ["vietinbank.vn"], "cat": "bank_impersonation"},
    "agribank": {"name": "Agribank", "domains": ["agribank.com.vn"], "cat": "bank_impersonation"},
    "acb": {"name": "ACB", "domains": ["acb.com.vn"], "cat": "bank_impersonation"},
    "tpbank": {"name": "TPBank", "domains": ["tpb.vn", "tpb.com.vn"], "cat": "bank_impersonation"},
    "sacombank": {"name": "Sacombank", "domains": ["sacombank.com.vn"], "cat": "bank_impersonation"},
    "vpbank": {"name": "VPBank", "domains": ["vpbank.com.vn"], "cat": "bank_impersonation"},
    "shb": {"name": "SHB", "domains": ["shb.com.vn"], "cat": "bank_impersonation"},
    "momo": {"name": "MoMo", "domains": ["momo.vn"], "cat": "bank_impersonation"},
    "viettelpost": {"name": "Viettel Post", "domains": ["viettelpost.vn", "viettelpost.com.vn"], "cat": "delivery_scam"},
    "ghtk": {"name": "GHTK", "domains": ["ghtk.vn"], "cat": "delivery_scam"},
    "ghn": {"name": "GHN", "domains": ["ghn.vn"], "cat": "delivery_scam"},
    "jtexpress": {"name": "J&T Express", "domains": ["jtexpress.vn"], "cat": "delivery_scam"},
    "vnpost": {"name": "VNPost", "domains": ["vnpost.vn"], "cat": "delivery_scam"},
    "ninjavan": {"name": "Ninja Van", "domains": ["ninjavan.co"], "cat": "delivery_scam"},
    "shopee": {"name": "Shopee", "domains": ["shopee.vn", "shopee.com"], "cat": "prize_scam"},
    "lazada": {"name": "Lazada", "domains": ["lazada.vn"], "cat": "prize_scam"},
    "tiktok": {"name": "TikTok", "domains": ["tiktok.com"], "cat": "prize_scam"},
    "viettel": {"name": "Viettel", "domains": ["viettel.vn", "viettel.com.vn"], "cat": "prize_scam"},
    "vinaphone": {"name": "Vinaphone", "domains": ["vinaphone.com.vn"], "cat": "prize_scam"},
    "mobifone": {"name": "MobiFone", "domains": ["mobifone.vn"], "cat": "prize_scam"},
    "vinfast": {"name": "VinFast", "domains": ["vinfast.vn"], "cat": "prize_scam"},
    "honda": {"name": "Honda", "domains": ["honda.com.vn"], "cat": "prize_scam"},
    "grab": {"name": "Grab", "domains": ["grab.com"], "cat": "prize_scam"},
    "evn": {"name": "EVN", "domains": ["evn.com.vn", "evnspc.vn", "evnhcmc.vn", "evnnpc.vn"], "cat": "other_scam"},
}

# Tên thương hiệu nhắc trong nội dung (không phải URL) — dùng cho phát hiện ngữ cảnh
BANK_NAMES_RE = re.compile(r"\b(?:vietcombank|vcb|bidv|techcombank|tcb|mb ?bank|vietinbank|agribank|acb|tpbank|sacombank|vpbank|shb|ngan hang|digibank|smartbanking|momo)\b")
SHIPPER_NAMES_RE = re.compile(r"\b(?:viettel ?post|ghtk|ghn|j&t|jt express|vnpost|buu dien|shopee express|ninja ?van|best express|spx|giao hang)\b")
