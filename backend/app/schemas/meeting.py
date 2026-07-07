from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MeetingCreate(BaseModel):
    type: str = Field(..., description="会议类型")
    title: str
    agenda: Optional[str] = None
    location: Optional[str] = None
    meeting_date: datetime
    organizer_id: Optional[int] = None


class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    agenda: Optional[str] = None
    content: Optional[str] = None
    minutes: Optional[str] = None
    location: Optional[str] = None
    meeting_date: Optional[datetime] = None
    status: Optional[str] = None


class MeetingResponse(BaseModel):
    id: int
    type: str
    title: str
    agenda: Optional[str] = None
    content: Optional[str] = None
    minutes: Optional[str] = None
    location: Optional[str] = None
    meeting_date: datetime
    status: str
    organizer_id: Optional[int] = None
    created_by: int
    summary: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class MeetingAttendeeResponse(BaseModel):
    id: int
    meeting_id: int
    user_id: int
    signed_in: bool
    signed_at: Optional[datetime] = None

    class Config:
        orm_mode = True
