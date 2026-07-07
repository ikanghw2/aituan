from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class NotificationCreate(BaseModel):
    title: str
    content: str
    channel: str = "wework_app"
    target_type: str = Field(..., description="all/class/user")
    target_ids: Optional[str] = None
    template_type: Optional[str] = None


class NotificationResponse(BaseModel):
    id: int
    title: str
    content: Optional[str] = None
    channel: str
    target_type: str
    target_ids: Optional[str] = None
    status: str
    sent_at: Optional[datetime] = None
    template_type: Optional[str] = None
    created_by: int
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True
