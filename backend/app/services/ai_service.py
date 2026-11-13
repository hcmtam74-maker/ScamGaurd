"""Cầu nối Backend FastAPI <-> module AI (ai-engine).

Dùng trong sms_router.py:

    from app.services.ai_service import check_sms
    from app.schemas import SmsCheckRequest, SmsCheckResponse

    @router.post("/sms/check", response_model=SmsCheckResponse)
    async def sms_check(req: SmsCheckRequest):
        return await check_sms(req.text, req.sender)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi.concurrency import run_in_threadpool

# <repo>/backend/app/services/ai_service.py -> <repo>/ai-engine
AI_ENGINE_DIR = Path(__file__).resolve().parents[3] / "ai-engine"
if str(AI_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_DIR))

from prediction.detector import get_detector  # noqa: E402

get_detector()  # nạp mô hình 1 lần khi khởi động Backend


async def check_sms(text: str, sender: Optional[str] = None) -> Dict[str, Any]:
    """Chạy phân tích trong threadpool để không chặn event loop.

    Trả về dict: is_scam, label, risk_score (0-1), risk_level (SAFE|LOW|MEDIUM|HIGH),
    category, category_vi, reasons[], recommendation, urls[], details{}.
    """
    return await run_in_threadpool(get_detector().analyze, text, sender)
