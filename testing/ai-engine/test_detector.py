"""Kiểm thử module AI: chạy `pytest testing/ai-engine -v` từ thư mục gốc ScamGuard."""
import sys
from pathlib import Path

import pytest

AI = Path(__file__).resolve().parents[2] / "ai-engine"
sys.path.insert(0, str(AI))

from preprocessing.text_cleaner import extract_urls, normalize, normalize_for_model  # noqa: E402
from prediction.detector import ScamDetector, analyze_sms  # noqa: E402


@pytest.fixture(scope="module")
def det():
    d = ScamDetector()
    assert d.has_model, "Chưa có models/sms_classifier.joblib — chạy training/train.py trước"
    return d


# ---------- Tiền xử lý ----------
def test_normalize_accents_and_case():
    assert normalize("TÀI KHOẢN Đã Bị KHÓA") == "tai khoan da bi khoa"


def test_normalize_obfuscation():
    assert "otp" in normalize("cung cap ma O T P ngay")
    assert "otp" in normalize("gui ma o.t.p cho em")


def test_extract_urls():
    urls = extract_urls("Truy cap https://vcb-xacthuc.top/login hoac bit.ly/3xKd9pQ de xac thuc")
    assert any("vcb-xacthuc.top" in u for u in urls) and any("bit.ly" in u for u in urls)


def test_model_input_masks_entities():
    t = normalize_for_model("Goi 0912345678, vao http://abc.top, ma 482913, nhan 5.000.000đ")
    assert "phonetoken" in t and "urltoken" in t and "codetoken" in t and "moneytoken" in t


# ---------- Tin nhắn bình thường ----------
NORMAL = [
    "Tối nay đi ăn ở đâu mọi người ơi?",
    "Mai họp lúc 9h phòng 302, nhớ mang laptop.",
    "Vietcombank: Ma OTP cua quy khach la 482913. Tuyet doi khong cung cap ma nay cho bat ky ai.",
    "Mã xác thực Grab của bạn là 5521. Vui lòng không chia sẻ mã này.",
    "TK 0071001234567 -1.250.000 VND luc 10:42 27/10. So du: 8.430.000 VND. ND: Thanh toan QR",
    "Anh vừa chuyển khoản tiền học phí cho em rồi nhé, em kiểm tra tài khoản giúp anh.",
    "GHN: Đơn hàng của bạn đã đến bưu cục Quận 7, shipper sẽ giao trong chiều nay. Hotline 1900 636 677.",
]


@pytest.mark.parametrize("text", NORMAL)
def test_normal_messages(det, text):
    r = det.analyze(text)
    assert not r["is_scam"], r


# ---------- Tin nhắn lừa đảo ----------
SCAM = [
    ("VCB Digibank: Tai khoan cua ban tam thoi bi gioi han. Dang nhap tai vcb-digibank.top de xac thuc trong hom nay.", "bank_impersonation"),
    ("Vui lòng cung cấp mã OTP vừa nhận được để xác nhận giao dịch 5.000.000đ.", "otp_request"),
    ("J&T: Bưu kiện của bạn bị hoàn do sai thông tin người nhận. Nhập lại địa chỉ tại jt-giaohang.cc trong 12h.", "delivery_scam"),
    ("CHUC MUNG!!! Ban da trung thuong 1 xe Wave Alpha. Lien he 0912345678 dong phi 500.000d de nhan giai.", "prize_scam"),
    ("Tôi là công an, bạn liên quan vụ rửa tiền. Chuyển tiền vào tài khoản an toàn 1903123456 để điều tra.", "other_scam"),
]


@pytest.mark.parametrize("text,cat", SCAM)
def test_scam_messages(det, text, cat):
    r = det.analyze(text)
    assert r["is_scam"], r
    assert r["category"] == cat, r
    assert r["reasons"], "Phải trả về lý do"
    assert r["risk_level"] in ("MEDIUM", "HIGH")


# ---------- Cùng từ khoá, khác ngữ cảnh ----------
PAIRS = [
    ("Ma OTP cua ban la 123456. Khong chia se ma nay cho bat ky ai.", "Hay gui lai ma OTP 123456 cho nhan vien de huy giao dich."),
    ("Chúc mừng bạn đã trúng tuyển vào Đại học Bách Khoa. Mời nhập học theo lịch.", "Chúc mừng bạn trúng thưởng xe SH, đóng phí 500.000đ để nhận giải."),
    ("Đơn hàng 123 đã giao thành công, cảm ơn bạn đã mua sắm.", "Đơn hàng của bạn bị giữ, nộp phí 29.000đ tại bit.ly/abc123 để nhận hàng."),
    ("Ba ơi con vừa chuyển tiền sinh hoạt cho ba rồi nhé.", "Ba ơi con đang cần gấp 5 triệu, ba chuyển vào STK 19036789012 giúp con."),
]


@pytest.mark.parametrize("ok,bad", PAIRS)
def test_same_keywords_different_context(det, ok, bad):
    a, b = det.analyze(ok), det.analyze(bad)
    assert not a["is_scam"], a
    assert b["is_scam"], b
    assert b["risk_score"] > a["risk_score"]


def test_negated_otp_warning_is_not_flagged(det):
    r = det.analyze("Ngân hàng không bao giờ yêu cầu bạn cung cấp mã OTP. Hãy bỏ qua tin nhắn đòi mã.")
    assert not r["is_scam"], r


# ---------- Hợp đồng dữ liệu cho Backend ----------
def test_result_schema(det):
    r = det.analyze("Bam bit.ly/abc de nhan thuong ngay")
    for k in ("is_scam", "label", "risk_score", "risk_level", "category", "category_vi", "reasons", "recommendation", "urls", "details"):
        assert k in r
    assert 0 <= r["risk_score"] <= 1
    import json
    json.dumps(r, ensure_ascii=False)  # phải serialize được


@pytest.mark.parametrize("text", ["", "   ", None, "a", "😀😀😀", "x" * 50000])
def test_edge_inputs_do_not_crash(det, text):
    r = det.analyze(text)
    assert isinstance(r["is_scam"], bool)


def test_empty_is_safe(det):
    assert det.analyze("")["risk_level"] == "SAFE"


def test_unaccented_equals_accented(det):
    a = det.analyze("Tài khoản của bạn bị khóa, xác thực tại vcb-xacthuc.top ngay")
    b = det.analyze("Tai khoan cua ban bi khoa, xac thuc tai vcb-xacthuc.top ngay")
    assert a["is_scam"] and b["is_scam"]


def test_official_domain_not_flagged_as_fake(det):
    r = det.analyze("Vietcombank: Xem sao kê tại https://vietcombank.com.vn/sao-ke. Hạn thanh toán ngày 25.")
    assert not r["is_scam"], r


def test_rules_only_mode_works():
    d = ScamDetector(use_model=False)
    assert d.analyze("Cung cap ma OTP cho nhan vien ngay")["is_scam"]
    assert d.analyze("Mai di hoc nho mang sach")["is_scam"] is False


def test_module_level_helper():
    assert analyze_sms("Mai họp lúc 9h")["is_scam"] is False
