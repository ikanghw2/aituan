from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.ai_document import AiDocument
from app.models.activity import Activity
from app.models.meeting import Meeting
from app.schemas.ai import AiGenerateRequest, AiGenerateResponse, AiChatRequest, AiChatResponse
from app.schemas.common import ApiResponse
from app.api.v1.auth import get_current_user
from app.services.ai_service import generate_document, chat_with_ai

router = APIRouter(prefix="/ai", tags=["AI 智能助手"])


@router.post("/generate", response_model=ApiResponse[AiGenerateResponse])
def ai_generate(data: AiGenerateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """AI 生成文档（新闻稿、会议纪要、活动策划等）"""
    try:
        content = generate_document(data.type, data.context)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Save to database
    doc = AiDocument(
        type=data.type,
        title=data.title,
        input_params=data.context,
        output=content,
        user_id=current_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # If generating news for an activity, auto-update the activity
    if data.type == "news":
        activity = db.query(Activity).filter(Activity.id == doc.source_id).first()
        if activity:
            activity.news_draft = content
            activity.news_ai_generated = 1
            db.commit()

    # If generating minutes for a meeting, auto-update the meeting
    if data.type == "minutes":
        meeting = db.query(Meeting).filter(Meeting.id == doc.source_id).first()
        if meeting:
            meeting.minutes = content
            db.commit()

    return ApiResponse(data=AiGenerateResponse(
        content=content,
        type=data.type,
        document_id=doc.id,
    ))


@router.post("/chat", response_model=ApiResponse[AiChatResponse])
def ai_chat(data: AiChatRequest, current_user: User = Depends(get_current_user)):
    """AI 智能问答"""
    try:
        answer = chat_with_ai(data.question, data.history)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return ApiResponse(data=AiChatResponse(answer=answer))


@router.get("/history", response_model=ApiResponse)
def list_ai_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """查看 AI 生成历史"""
    docs = db.query(AiDocument).filter(
        AiDocument.user_id == current_user.id
    ).order_by(AiDocument.created_at.desc()).limit(50).all()
    return ApiResponse(data=[{
        "id": d.id,
        "type": d.type,
        "title": d.title,
        "created_at": d.created_at,
    } for d in docs])
