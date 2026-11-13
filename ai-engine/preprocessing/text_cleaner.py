"""Tiền xử lý văn bản SMS tiếng Việt cho ScamGuard.

Mục tiêu: đưa mọi biến thể của cùng một nội dung (có dấu / không dấu, viết hoa,
thừa khoảng trắng, ký tự lạ, số điện thoại, đường dẫn...) về một dạng chuẩn để
cả bộ luật lẫn mô hình học máy xử lý ổn định.

Hai hàm chính:
    normalize(text)            -> chuỗi không dấu, chữ thường (dùng cho bộ luật)
    normalize_for_model(text)  -> như trên nhưng thay URL/SĐT/số tiền/mã số bằng token
                                  (dùng làm đầu vào cho TF-IDF)
"""
from __future__ import annotations

import re
import unicodedata
from typing import List

# ---------------------------------------------------------------------------
# Regex
# ---------------------------------------------------------------------------
URL_RE = re.compile(
    r"(?:(?:https?://|www\.)[^\s<>\"']+)"
    r"|(?:\b[a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*\.(?:com|net|org|vn|top|xyz|vip|info|cc|icu|site|online|club|shop|link|click|live|me|co|io|ly|gl)\b(?:/[^\s<>\"']*)?)",
    re.IGNORECASE,
)
SHORT_LINK_RE = re.compile(
    r"\b(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|cutt\.ly|rb\.gy|shorturl\.at|s\.id|t\.ly)/[^\s]+",
    re.IGNORECASE,
)
# SĐT Việt Nam: 0xxxxxxxxx hoặc +84xxxxxxxxx, hoặc đầu số tổng đài 1800/1900xxxx
PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)[\s.\-]?\d{2,3}[\s.\-]?\d{3}[\s.\-]?\d{3,4}(?!\d)|\b1[89]00[\s.\-]?\d{4}\b")
MONEY_RE = re.compile(
    r"\b\d{1,3}(?:[.,]\d{3})+\s*(?:vnd|vnđ|d|đ|dong|đồng)?\b|\b\d+(?:[.,]\d+)?\s*(?:k|tr|trieu|triệu|ty|tỷ|nghin|nghìn|ngan|ngàn)\b|\b\d{4,}\s*(?:vnd|vnđ|d|đ|dong|đồng)\b",
    re.IGNORECASE,
)
CODE_RE = re.compile(r"(?<![\w])\d{4,8}(?![\w])")
MULTISPACE_RE = re.compile(r"\s+")


# ---------------------------------------------------------------------------
# Chuẩn hoá cơ bản
# ---------------------------------------------------------------------------
def remove_accents(text: str) -> str:
    """Bỏ dấu tiếng Việt (đ -> d)."""
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFD", text)
    return "".join(c for c in nfkd if unicodedata.category(c) != "Mn")


_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "@": "a", "$": "s"})


def _collapse_obfuscation(text: str) -> str:
    """Gộp các kiểu viết tách chữ để né bộ lọc: 'O T P' -> 'otp', 'o.t.p' -> 'otp',
    'tr.ung th.uong' -> 'trung thuong'. Chỉ xử lý các cụm ký tự đơn lẻ."""
    # chuỗi >=3 chữ cái đơn tách bằng dấu cách/chấm/gạch
    def _join(m: re.Match) -> str:
        return re.sub(r"[\s.\-_*]", "", m.group(0))

    text = re.sub(r"\b(?:[a-z][\s.\-_*]){2,}[a-z]\b", _join, text)
    # dấu chấm/gạch/sao chen giữa chữ: tr.ung -> trung (chỉ khi cả hai phía là chữ)
    text = re.sub(r"(?<=[a-z])[.\-_*](?=[a-z]{2,}\b)(?![a-z]*\.[a-z]{2,4}\b)", "", text)
    return text


def normalize(text: str) -> str:
    """Chuẩn hoá chung: NFC, bỏ dấu, chữ thường, gọn khoảng trắng, gộp ký tự lặp."""
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFC", text)
    text = remove_accents(text).lower()
    # ký tự điều khiển / zero-width
    text = re.sub(r"[​-‏‪-‮﻿]", "", text)
    # kéo dài chữ: 'khoaaaa' -> 'khoaa'
    text = re.sub(r"(.)\1{3,}", r"\1\1", text)
    text = _collapse_obfuscation(text)
    return MULTISPACE_RE.sub(" ", text).strip()


# ---------------------------------------------------------------------------
# Trích xuất thực thể
# ---------------------------------------------------------------------------
def extract_urls(text: str) -> List[str]:
    """Trả về danh sách URL/tên miền xuất hiện trong tin nhắn (giữ nguyên chữ thường)."""
    if not isinstance(text, str):
        return []
    found: List[str] = []
    for m in URL_RE.finditer(text):
        u = m.group(0).rstrip(".,;:!?)\"'")
        if u and u.lower() not in (x.lower() for x in found):
            found.append(u)
    for m in SHORT_LINK_RE.finditer(text):
        u = m.group(0).rstrip(".,;:!?)\"'")
        if not any(u.lower() in x.lower() or x.lower() in u.lower() for x in found):
            found.append(u)
    return found


def extract_phones(text: str) -> List[str]:
    return [m.group(0) for m in PHONE_RE.finditer(text or "")]


def mask_entities(text: str) -> str:
    """Thay thực thể bằng token để mô hình học 'có link', 'có số điện thoại'... thay vì giá trị cụ thể."""
    t = unicodedata.normalize("NFC", text or "")
    t = URL_RE.sub(" urltoken ", t)
    t = SHORT_LINK_RE.sub(" urltoken ", t)
    t = PHONE_RE.sub(" phonetoken ", t)
    t = MONEY_RE.sub(" moneytoken ", t)
    return t


def normalize_for_model(text: str) -> str:
    """Đầu vào cho TF-IDF: che thực thể -> chuẩn hoá -> thay mã số bằng token."""
    t = normalize(mask_entities(text))
    t = CODE_RE.sub(" codetoken ", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t)  # bỏ dấu câu, giữ chữ + số
    return MULTISPACE_RE.sub(" ", t).strip()
