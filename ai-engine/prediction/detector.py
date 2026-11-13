"""ScamDetector — module AI phát hiện SMS lừa đảo cho ScamGuard (Backend gọi trực tiếp).

Kiến trúc lai (hybrid):
  1) Bộ luật từ khoá / mẫu câu (rules.py) + heuristic URL (url_heuristics.py)  -> điểm luật, lý do
  2) Mô hình học máy TF-IDF + Logistic Regression (training/train.py)           -> xác suất 6 lớp
  3) Bộ chấm điểm rủi ro (risk_scoring.py) trộn hai điểm, giảm điểm với ngữ cảnh hợp lệ
Không phụ thuộc hoàn toàn vào AI hay danh sách đen — đúng định hướng 3 lớp trong tài liệu ScamGuard.

Dùng:
    from prediction.detector import analyze_sms
    result = analyze_sms("VCB: tai khoan bi khoa, xac thuc tai vcb-xacthuc.top")
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]  # thư mục ai-engine
if str(ROOT) not in sys.path:  # để pickle tìm thấy preprocessing.*
    sys.path.insert(0, str(ROOT))

from preprocessing.text_cleaner import extract_urls, mask_entities, normalize  # noqa: E402
from prediction.rules import (  # noqa: E402
    BANK_NAMES_RE, CATEGORIES, CATEGORY_VI, LEGIT_CONTEXTS, RECOMMENDATIONS, SHIPPER_NAMES_RE, SIGNALS,
)
from prediction.url_heuristics import analyze_url  # noqa: E402
from prediction.risk_scoring import combine_scores, level_for, noisy_or  # noqa: E402

MODEL_PATH = ROOT / "models" / "sms_classifier.joblib"
NEGATION_RE = re.compile(r"\b(?:khong|dung|chua|cam|tuyet doi|chang|ko)\b[^.!?]{0,30}$")
INNER_NEG_RE = re.compile(r"\b(?:khong|dung|tuyet doi|ko)\b")
MAX_LEN = 2000


class ScamDetector:
    def __init__(self, model_path: Optional[Path] = MODEL_PATH, use_model: bool = True):
        self.pipeline = None
        self.classes: List[str] = []
        self.model_info: Dict[str, Any] = {}
        if use_model and model_path and Path(model_path).exists():
            import joblib

            bundle = joblib.load(model_path)
            self.pipeline = bundle["pipeline"]
            self.classes = list(self.pipeline.classes_)
            self.model_info = bundle.get("metadata", {})

    # ------------------------------------------------------------------
    @property
    def has_model(self) -> bool:
        return self.pipeline is not None

    def _ml_probs(self, text: str) -> Dict[str, float]:
        if not self.has_model:
            return {}
        p = self.pipeline.predict_proba([text])[0]
        return {c: float(v) for c, v in zip(self.classes, p)}

    # ------------------------------------------------------------------
    def analyze(self, text: str, sender: Optional[str] = None) -> Dict[str, Any]:
        """Phân tích 1 tin nhắn. Trả về dict JSON-serializable (xem README)."""
        text = (text or "")[:MAX_LEN]
        if not text.strip():
            return self._result("normal", 0.0, 0.0, 0.0, [], [], {}, [], False)

        masked = normalize(mask_entities(text))
        urls = extract_urls(text)

        # ---- 1. Bộ luật ----
        hits, cat_rule = [], {c: [] for c in CATEGORIES}
        generic = []
        has_hard = False
        for sig in SIGNALS:
            for m in sig.pattern.finditer(masked):
                if sig.negatable and (NEGATION_RE.search(masked[max(0, m.start() - 30): m.start()]) or INNER_NEG_RE.search(m.group(0))):
                    continue
                hits.append((sig.weight, sig.reason, sig.id))
                (generic if sig.category == "generic" else cat_rule[sig.category]).append(sig.weight)
                has_hard |= sig.hard
                break  # mỗi tín hiệu tính 1 lần

        # ---- 2. URL ----
        url_reports = [analyze_url(u) for u in urls]
        for r in url_reports:
            for f in r.findings:
                hits.append((f.weight, f.reason, f"url:{r.host}"))
                (generic if f.category == "generic" else cat_rule[f.category]).append(f.weight)
                has_hard |= f.hard
        has_untrusted_url = any(not r.trusted for r in url_reports)

        # ngữ cảnh thương hiệu: nhắc ngân hàng/đơn vị vận chuyển + thao tác đáng ngờ
        base_weights = [h[0] for h in hits]
        rule_raw = noisy_or(base_weights)
        if has_untrusted_url and rule_raw > 0.3:
            if BANK_NAMES_RE.search(masked):
                cat_rule["bank_impersonation"].append(0.3)
            if SHIPPER_NAMES_RE.search(masked):
                cat_rule["delivery_scam"].append(0.3)
        if has_untrusted_url and (cat_rule["bank_impersonation"] or cat_rule["delivery_scam"] or cat_rule["prize_scam"]):
            rule_raw = noisy_or(base_weights + [0.1])  # link lạ trong tin nhắn đã có dấu hiệu

        # ---- 3. Mô hình ML ----
        ml = self._ml_probs(text)
        ml_score = 1.0 - ml.get("normal", 1.0) if ml else 0.0

        # ---- 4. Ngữ cảnh hợp lệ (giảm điểm) ----
        legit = [c for c in LEGIT_CONTEXTS if c.pattern.search(masked)]
        reduction = max((c.reduction for c in legit), default=0.0)
        if has_hard:
            reduction *= 0.2 if any("url:" in h[2] for h in hits) else 0.4
        rule_score = rule_raw * (1 - reduction)
        ml_score_adj = ml_score * (1 - reduction)

        final = combine_scores(ml_score_adj, rule_score, has_model=self.has_model)

        # ---- 5. Chọn nhóm ----
        category = self._pick_category(ml, cat_rule, final)

        # ---- 6. Lý do ----
        reasons = self._reasons(hits, ml, ml_score_adj, category, legit, final)

        return self._result(category, final, ml_score_adj, rule_score, reasons, urls, ml, legit, has_hard)

    # ------------------------------------------------------------------
    def _pick_category(self, ml: Dict[str, float], cat_rule: Dict[str, List[float]], final: float) -> str:
        if level_for(final) == "SAFE":
            return "normal"
        ml_scam = {c: ml.get(c, 0.0) for c in CATEGORIES}
        tot = sum(ml_scam.values()) or 1.0
        score = {}
        for c in CATEGORIES:
            score[c] = 0.35 * (ml_scam[c] / tot if ml else 0.0) + 0.65 * min(1.0, noisy_or(cat_rule[c]))
            if not ml:
                score[c] = noisy_or(cat_rule[c])
        best = max(score, key=score.get)
        return best if score[best] > 0 else "other_scam"

    def _reasons(self, hits, ml, ml_score, category, legit, final) -> List[str]:
        out: List[str] = []
        seen = set()
        for w, reason, _ in sorted(hits, key=lambda h: -h[0]):
            if reason not in seen:
                seen.add(reason)
                out.append(reason)
        if self.has_model and ml_score >= 0.5 and category != "normal":
            out.append(f"Mô hình AI nhận diện nội dung giống tin nhắn lừa đảo nhóm “{CATEGORY_VI[category]}” (độ tin cậy {ml_score:.0%})")
        if level_for(final) == "SAFE" and legit:
            out = [c.reason for c in legit]
        return out[:6]

    def _result(self, category, final, ml_score, rule_score, reasons, urls, ml, legit, has_hard) -> Dict[str, Any]:
        level = level_for(final)
        is_scam = level in ("MEDIUM", "HIGH")
        rec_key = category if is_scam else ("suspicious" if level == "LOW" else "normal")
        return {
            "is_scam": is_scam,
            "label": "scam" if is_scam else "normal",
            "risk_score": round(final, 4),
            "risk_level": level,
            "category": category if is_scam or level == "LOW" else "normal",
            "category_vi": CATEGORY_VI[category if is_scam or level == "LOW" else "normal"],
            "reasons": reasons,
            "recommendation": RECOMMENDATIONS.get(rec_key, RECOMMENDATIONS["normal"]),
            "urls": urls,
            "details": {
                "ml_score": round(ml_score, 4),
                "rule_score": round(rule_score, 4),
                "ml_probabilities": {k: round(v, 4) for k, v in ml.items()},
                "legit_context": [c.id for c in legit],
                "mode": "hybrid" if self.has_model else "rules_only",
            },
        }


# ----------------------------------------------------------------------
_default: Optional[ScamDetector] = None


def get_detector() -> ScamDetector:
    global _default
    if _default is None:
        _default = ScamDetector()
    return _default


def analyze_sms(text: str, sender: Optional[str] = None) -> Dict[str, Any]:
    """Hàm tiện dụng cho Backend: nạp mô hình 1 lần, phân tích 1 tin nhắn."""
    return get_detector().analyze(text, sender)
