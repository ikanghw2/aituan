from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import User
from app.models.meeting import Meeting
from app.models.activity import Activity
from app.models.dues import Due
from app.schemas.common import ApiResponse
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["仪表盘"])


@router.get("/stats", response_model=ApiResponse)
def get_dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """获取仪表盘统计数据"""
    total_members = db.query(User).count()
    total_meetings = db.query(Meeting).count()
    total_activities = db.query(Activity).count()

    # Upcoming meetings (next 7 days)
    now = datetime.now()
    week_later = now + timedelta(days=7)
    upcoming_meetings = db.query(Meeting).filter(
        Meeting.meeting_date.between(now, week_later),
    ).count()

    # Overdue dues
    overdue_dues = db.query(Due).filter(Due.status == "overdue").count()

    # Recent activities (last 5)
    recent_activities = db.query(Activity).order_by(
        Activity.created_at.desc()
    ).limit(5).all()

    return ApiResponse(data={
        "total_members": total_members,
        "total_meetings": total_meetings,
        "total_activities": total_activities,
        "upcoming_meetings": upcoming_meetings,
        "overdue_dues": overdue_dues,
        "recent_activities": [
            {"id": a.id, "title": a.title, "status": a.status, "date": a.activity_date}
            for a in recent_activities
        ],
    })


@router.get("/calendar", response_model=ApiResponse)
def get_calendar_events(
    start: str = None,
    end: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取日历事件（会议+活动）"""
    query_start = datetime.strptime(start, "%Y-%m-%d") if start else datetime.now()
    query_end = datetime.strptime(end, "%Y-%m-%d") if end else (query_start + timedelta(days=30))

    meetings = db.query(Meeting).filter(
        Meeting.meeting_date.between(query_start, query_end),
    ).all()

    activities = db.query(Activity).filter(
        Activity.activity_date.between(query_start, query_end),
    ).all()

    events = []
    for m in meetings:
        events.append({
            "id": f"meeting_{m.id}",
            "title": m.title,
            "start": m.meeting_date.isoformat(),
            "type": "meeting",
            "status": m.status,
        })
    for a in activities:
        events.append({
            "id": f"activity_{a.id}",
            "title": a.title,
            "start": a.activity_date.isoformat(),
            "type": "activity",
            "status": a.status,
        })

    return ApiResponse(data=events)
