"""Cơ chế đánh giá mức độ nguy hiểm của tin nhắn."""
from __future__ import annotations

from typing import Iterable

# Ngưỡng mức rủi ro (điểm 0..1)
LEVEL_THRESHOLDS = [(0.30, "SAFE"), (0.50, "LOW"), (0.75, "MEDIUM")]  # >= 0.75 -> HIGH
LEVEL_VI = {"SAFE": "An toàn", "LOW": "Đáng ngờ nhẹ", "MEDIUM": "Nguy hiểm", "HIGH": "Rất nguy hiểm"}


def noisy_or(weights: Iterable[float]) -> float:
    """Gộp các tín hiệu độc lập: 1 - Π(1 - w)."""
    p = 1.0
    for w in weights:
        p *= 1.0 - max(0.0, min(1.0, w))
    return 1.0 - p


def combine_scores(ml_score: float, rule_score: float, has_model: bool = True) -> float:
    """Trộn điểm mô hình và điểm luật. Lấy điểm cao hơn làm chính, điểm thấp hơn bổ trợ,
    để một lớp phát hiện mạnh là đủ cảnh báo (không để lớp còn lại 'bỏ sót' kéo xuống quá nhiều)."""
    if not has_model:
        return rule_score
    hi, lo = max(ml_score, rule_score), min(ml_score, rule_score)
    return min(1.0, 0.85 * hi + 0.15 * lo)


def level_for(score: float) -> str:
    for thr, name in LEVEL_THRESHOLDS:
        if score < thr:
            return name
    return "HIGH"
