"""Phân tích nhanh URL xuất hiện trong SMS (chỉ phục vụ chấm điểm tin nhắn).

Phần kiểm tra URL chuyên sâu thuộc module `url-detection/`; ở đây chỉ dùng các
heuristic nhẹ, chạy offline, để tin nhắn chứa liên kết giả mạo được nâng điểm rủi ro.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List
from urllib.parse import urlparse

from preprocessing.text_cleaner import remove_accents
from .rules import BRAND_DOMAINS

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "shorturl.at", "s.id", "t.ly", "ow.ly", "tiny.cc"}
RISKY_TLDS = {"top", "xyz", "vip", "info", "cc", "icu", "site", "online", "club", "link", "click", "live", "shop", "buzz", "work", "monster", "cfd", "sbs"}
SUSPICIOUS_WORDS = ("xacthuc", "verify", "update", "mokhoa", "login", "secure", "support", "cskh", "capnhat", "xacminh", "nhanqua", "khuyenmai", "hotro", "baomat", "redelivery", "appeal", "chuanhoa")
SECOND_LEVEL = {"com", "net", "org", "gov", "edu", "co", "ac"}


@dataclass
class UrlFinding:
    weight: float
    reason: str
    category: str = "generic"
    hard: bool = False


@dataclass
class UrlReport:
    url: str
    host: str
    registered_domain: str
    trusted: bool
    findings: List[UrlFinding]


def _host(url: str) -> str:
    u = url if re.match(r"^[a-z]+://", url, re.I) else "http://" + url
    try:
        return (urlparse(u).hostname or "").lower().strip(".")
    except ValueError:
        return ""


def registered_domain(host: str) -> str:
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    if parts[-2] in SECOND_LEVEL and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def analyze_url(url: str) -> UrlReport:
    host = remove_accents(_host(url))
    reg = registered_domain(host)
    findings: List[UrlFinding] = []

    # 1) Tên miền chính chủ (whitelist nội bộ)
    trusted = any(reg == d for info in BRAND_DOMAINS.values() for d in info["domains"])  # type: ignore[union-attr]
    if trusted:
        return UrlReport(url, host, reg, True, [])

    # 2) Giả mạo thương hiệu: chứa tên thương hiệu nhưng không phải tên miền chính chủ
    label_text = host.rsplit(".", 1)[0] if "." in host else host
    tokens = [t for t in re.split(r"[.\-_\d]+", label_text) if t]
    for slug, info in BRAND_DOMAINS.items():
        hit = any(t == slug or (len(slug) >= 5 and slug in t) for t in tokens)
        if hit:
            findings.append(UrlFinding(0.8, f"Tên miền “{host}” giả mạo thương hiệu {info['name']} (không phải {info['domains'][0]})", str(info["cat"]), hard=True))  # type: ignore[index]
            break

    # 3) Link rút gọn
    if reg in SHORTENERS or host in SHORTENERS:
        findings.append(UrlFinding(0.4, f"Liên kết rút gọn ({host}) che giấu địa chỉ thật", hard=True))

    # 4) IP thay cho tên miền
    if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
        findings.append(UrlFinding(0.6, "Liên kết dùng địa chỉ IP thay vì tên miền", hard=True))

    # 5) Đuôi tên miền rủi ro
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    if tld in RISKY_TLDS:
        findings.append(UrlFinding(0.35, f"Đuôi tên miền .{tld} thường bị lạm dụng cho trang lừa đảo"))

    # 6) Từ khoá đáng ngờ trong tên miền
    low = host.replace("-", "")
    if any(w in low for w in SUSPICIOUS_WORDS):
        findings.append(UrlFinding(0.35, "Tên miền chứa từ khoá kiểu 'xác thực / cập nhật / đăng nhập'"))

    # 7) Punycode, ký tự @, nhiều dấu gạch/chấm
    if "xn--" in host or "@" in url:
        findings.append(UrlFinding(0.5, "Tên miền chứa ký tự mã hoá/ẩn (punycode hoặc @)", hard=True))
    if host.count("-") >= 3 or host.count(".") >= 4:
        findings.append(UrlFinding(0.25, "Tên miền có cấu trúc rối bất thường"))

    return UrlReport(url, host, reg, False, findings)
