from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.user import User
from app.models.activity import Activity, ActivityParticipant
from app.schemas.activity import ActivityCreate, ActivityUpdate, ActivityResponse
from app.schemas.common import ApiResponse, PaginatedResponse
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/activities", tags=["团日活动"])


@router.get("/", response_model=ApiResponse[PaginatedResponse])
def list_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Activity)
    if status:
        query = query.filter(Activity.status == status)
    query = query.order_by(Activity.activity_date.desc())

    total = query.count()
    activities = query.offset((page - 1) * page_size).limit(page_size).all()
    items = [ActivityResponse.from_orm(a) for a in activities]

    return ApiResponse(data=PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    ))


@router.post("/", response_model=ApiResponse[ActivityResponse])
def create_activity(data: ActivityCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    activity = Activity(
        title=data.title,
        theme=data.theme,
        description=data.description,
        location=data.location,
        activity_date=data.activity_date,
        deadline=data.deadline,
        max_participants=data.max_participants,
        plan=data.plan,
        created_by=current_user.id,
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return ApiResponse(data=ActivityResponse.from_orm(activity))


@router.get("/{activity_id}", response_model=ApiResponse[ActivityResponse])
def get_activity(activity_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="活动不存在")
    return ApiResponse(data=ActivityResponse.from_orm(activity))


@router.put("/{activity_id}", response_model=ApiResponse[ActivityResponse])
def update_activity(activity_id: int, data: ActivityUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="活动不存在")
    for key, value in data.dict(exclude_none=True).items():
        setattr(activity, key, value)
    db.commit()
    db.refresh(activity)
    return ApiResponse(data=ActivityResponse.from_orm(activity))


@router.post("/{activity_id}/signin", response_model=ApiResponse)
def sign_in_activity(activity_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="活动不存在")
    participant = db.query(ActivityParticipant).filter(
        ActivityParticipant.activity_id == activity_id,
        ActivityParticipant.user_id == current_user.id,
    ).first()
    if not participant:
        participant = ActivityParticipant(activity_id=activity_id, user_id=current_user.id)
        db.add(participant)
    participant.signed_in = 1
    from datetime import datetime
    participant.signed_at = datetime.now()
    db.commit()
    return ApiResponse(message="签到成功")


@router.post("/{activity_id}/register", response_model=ApiResponse)
def register_activity(activity_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="活动不存在")
    existing = db.query(ActivityParticipant).filter(
        ActivityParticipant.activity_id == activity_id,
        ActivityParticipant.user_id == current_user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="已报名该活动")
    participant = ActivityParticipant(activity_id=activity_id, user_id=current_user.id)
    db.add(participant)
    db.commit()
    return ApiResponse(message="报名成功")
