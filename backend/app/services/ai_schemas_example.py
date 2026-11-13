"""Gợi ý schema Pydantic khớp với kết quả của ai-engine (chép vào app/schemas.py nếu cần)."""
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class SmsCheckRequest(BaseModel):
    text: str = Field(..., max_length=2000)
    sender: Optional[str] = None


class SmsCheckResponse(BaseModel):
    is_scam: bool
    label: Literal["scam", "normal"]
    risk_score: float = Field(..., ge=0, le=1)
    risk_level: Literal["SAFE", "LOW", "MEDIUM", "HIGH"]
    category: str
    category_vi: str
    reasons: List[str]
    recommendation: str
    urls: List[str]
    details: Dict
