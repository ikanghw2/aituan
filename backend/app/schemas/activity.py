from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ActivityCreate(BaseModel):
    title: str
    theme: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    activity_date: datetime
    deadline: Optional[datetime] = None
    max_participants: Optional[int] = None
    plan: Optional[str] = None


class ActivityUpdate(BaseModel):
    title: Optional[str] = None
    theme: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    activity_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    max_participants: Optional[int] = None
    plan: Optional[str] = None
    status: Optional[str] = None
    news_draft: Optional[str] = None
    summary: Optional[str] = None


class ActivityResponse(BaseModel):
    id: int
    title: str
    theme: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    activity_date: datetime
    deadline: Optional[datetime] = None
    max_participants: Optional[int] = None
    plan: Optional[str] = None
    plan_ai_generated: int
    news_draft: Optional[str] = None
    news_ai_generated: int
    status: str
    created_by: int
    summary: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True
