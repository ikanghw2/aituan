from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.user import User
from app.models.meeting import Meeting, MeetingAttendee, MeetingType, MeetingStatus
from app.schemas.meeting import MeetingCreate, MeetingUpdate, MeetingResponse
from app.schemas.common import ApiResponse, PaginatedResponse
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/meetings", tags=["三会两制一课"])


@router.get("/", response_model=ApiResponse[PaginatedResponse])
def list_meetings(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Meeting)
    if type:
        query = query.filter(Meeting.type == type)
    if status:
        query = query.filter(Meeting.status == status)
    query = query.order_by(Meeting.meeting_date.desc())

    total = query.count()
    meetings = query.offset((page - 1) * page_size).limit(page_size).all()
    items = [MeetingResponse.from_orm(m) for m in meetings]

    return ApiResponse(data=PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    ))


@router.post("/", response_model=ApiResponse[MeetingResponse])
def create_meeting(data: MeetingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    meeting = Meeting(
        type=data.type,
        title=data.title,
        agenda=data.agenda,
        location=data.location,
        meeting_date=data.meeting_date,
        organizer_id=data.organizer_id or current_user.id,
        created_by=current_user.id,
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return ApiResponse(data=MeetingResponse.from_orm(meeting))


@router.get("/{meeting_id}", response_model=ApiResponse[MeetingResponse])
def get_meeting(meeting_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")
    return ApiResponse(data=MeetingResponse.from_orm(meeting))


@router.put("/{meeting_id}", response_model=ApiResponse[MeetingResponse])
def update_meeting(meeting_id: int, data: MeetingUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")
    for key, value in data.dict(exclude_none=True).items():
        setattr(meeting, key, value)
    db.commit()
    db.refresh(meeting)
    return ApiResponse(data=MeetingResponse.from_orm(meeting))


@router.post("/{meeting_id}/signin", response_model=ApiResponse)
def sign_in_meeting(meeting_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="会议不存在")
    attendee = db.query(MeetingAttendee).filter(
        MeetingAttendee.meeting_id == meeting_id,
        MeetingAttendee.user_id == current_user.id,
    ).first()
    if not attendee:
        attendee = MeetingAttendee(meeting_id=meeting_id, user_id=current_user.id, signed_in=True)
        db.add(attendee)
    else:
        attendee.signed_in = True
    from datetime import datetime
    attendee.signed_at = datetime.now()
    db.commit()
    return ApiResponse(message="签到成功")


@router.get("/{meeting_id}/attendees", response_model=ApiResponse)
def list_attendees(meeting_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attendees = db.query(MeetingAttendee).filter(MeetingAttendee.meeting_id == meeting_id).all()
    result = []
    for a in attendees:
        user = db.query(User).filter(User.id == a.user_id).first()
        result.append({
            "user_id": a.user_id,
            "user_name": user.name if user else "",
            "signed_in": a.signed_in,
            "signed_at": a.signed_at,
        })
    return ApiResponse(data=result)
