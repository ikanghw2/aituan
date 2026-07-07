from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


class DueCreate(BaseModel):
    user_id: int
    period: str = Field(..., description="团费周期，如 2025-Q1")
    amount: float = 0.2
    remark: Optional[str] = None


class DueUpdate(BaseModel):
    paid_amount: Optional[float] = None
    paid_at: Optional[date] = None
    status: Optional[str] = None
    remark: Optional[str] = None


class DueResponse(BaseModel):
    id: int
    user_id: int
    period: str
    amount: float
    paid_amount: Optional[float] = None
    paid_at: Optional[date] = None
    status: str
    remark: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True
