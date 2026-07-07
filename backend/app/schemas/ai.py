from pydantic import BaseModel, Field
from typing import Optional


class AiGenerateRequest(BaseModel):
    type: str = Field(..., description="生成类型: news/minutes/plan/summary/recommend")
    title: Optional[str] = None
    context: str = Field(..., description="上下文信息，如活动内容、会议记录等")


class AiGenerateResponse(BaseModel):
    content: str
    type: str
    document_id: Optional[int] = None


class AiChatRequest(BaseModel):
    question: str
    history: Optional[list] = None


class AiChatResponse(BaseModel):
    answer: str
