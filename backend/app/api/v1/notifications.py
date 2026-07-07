from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.user import User
from app.models.notification import Notification, NotificationChannel
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.schemas.common import ApiResponse
from app.api.v1.auth import get_current_user
from app.services.wework import send_text_message

router = APIRouter(prefix="/notifications", tags=["消息通知"])


@router.get("/", response_model=ApiResponse)
def list_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Notification).order_by(Notification.created_at.desc())
    total = query.count()
    notifications = query.offset((page - 1) * page_size).limit(page_size).all()
    items = [NotificationResponse.from_orm(n) for n in notifications]
    return ApiResponse(data={
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    })


@router.post("/", response_model=ApiResponse[NotificationResponse])
def create_notification(data: NotificationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notification = Notification(
        title=data.title,
        content=data.content,
        channel=data.channel,
        target_type=data.target_type,
        target_ids=data.target_ids,
        template_type=data.template_type,
        created_by=current_user.id,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    # Auto-send if wework channel
    if data.channel == "wework_app":
        try:
            user_ids = data.target_ids.split(",") if data.target_ids else []
            send_text_message(user_ids, f"{data.title}\n{data.content}")
            notification.status = "sent"
            from datetime import datetime
            notification.sent_at = datetime.now()
            db.commit()
        except Exception as e:
            notification.status = "failed"
            db.commit()

    return ApiResponse(data=NotificationResponse.from_orm(notification))


@router.post("/send-test", response_model=ApiResponse)
def send_test_notification(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """发送测试通知到当前用户的企业微信"""
    if not current_user.wework_userid:
        raise HTTPException(status_code=400, detail="当前用户未绑定企业微信")
    result = send_text_message([current_user.wework_userid], "这是一条来自 AI 团务管理平台的测试消息 ✅")
    return ApiResponse(data=result)
