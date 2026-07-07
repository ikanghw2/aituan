from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


class MemberCreate(BaseModel):
    user_id: int
    join_date: Optional[date] = None
    league_organization: Optional[str] = None
    status: Optional[str] = "active"
    notes: Optional[str] = None


class MemberUpdate(BaseModel):
    join_date: Optional[date] = None
    league_organization: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class MemberResponse(BaseModel):
    id: int
    user_id: int
    join_date: Optional[date] = None
    league_organization: Optional[str] = None
    status: str
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True
