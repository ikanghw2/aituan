from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    student_id: str = Field(..., description="学号")
    name: str = Field(..., description="姓名")
    phone: Optional[str] = None
    email: Optional[str] = None
    class_name: Optional[str] = None
    department: Optional[str] = None
    password: str = Field(..., min_length=6, description="密码")


class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    class_name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    political_status: Optional[str] = None


class UserLogin(BaseModel):
    student_id: str
    password: str


class UserResponse(BaseModel):
    id: int
    student_id: str
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    class_name: Optional[str] = None
    department: Optional[str] = None
    role: str
    political_status: Optional[str] = None
    wework_userid: Optional[str] = None
    is_active: bool
    avatar: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
