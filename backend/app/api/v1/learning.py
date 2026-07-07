from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.learning import LearningTask, LearningSubmission
from app.api.v1.auth import get_current_user
from app.schemas.common import ApiResponse
from app.services.learning_service import push_learning_to_wework, format_learning_for_wework
from typing import Optional
from datetime import date, datetime, timedelta

router = APIRouter(prefix="/learning", tags=["每日一学"])


@router.get("/", response_model=ApiResponse)
def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(LearningTask)
    if status:
        query = query.filter(LearningTask.status == status)
    if category:
        query = query.filter(LearningTask.category == category)
    query = query.order_by(LearningTask.scheduled_date.desc(), LearningTask.created_at.desc())

    total = query.count()
    tasks = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for t in tasks:
        # Count submissions
        total_submissions = db.query(LearningSubmission).filter(LearningSubmission.task_id == t.id).count()
        completed_submissions = db.query(LearningSubmission).filter(
            LearningSubmission.task_id == t.id,
            LearningSubmission.status == "completed",
        ).count()
        items.append({
            "id": t.id,
            "title": t.title,
            "category": t.category,
            "summary": t.summary,
            "scheduled_date": t.scheduled_date,
            "status": t.status,
            "total_members": total_submissions,
            "completed_count": completed_submissions,
            "push_to_wework": t.push_to_wework,
            "created_at": t.created_at,
        })

    return ApiResponse(data={
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    })


@router.post("/", response_model=ApiResponse)
def create_task(
    title: str = Body(...),
    content: str = Body(...),
    summary: str = Body(""),
    category: str = Body("政治理论"),
    scheduled_date: Optional[str] = Body(None),
    push_to_wework: bool = Body(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = LearningTask(
        title=title,
        content=content,
        summary=summary,
        category=category,
        scheduled_date=datetime.strptime(scheduled_date, "%Y-%m-%d").date() if scheduled_date else date.today(),
        push_to_wework=1 if push_to_wework else 0,
        created_by=current_user.id,
        status="published",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Auto push to WeWork if enabled
    if push_to_wework:
        try:
            members = db.query(User).filter(User.is_active == True).all()
            wework_ids = [m.wework_userid for m in members if m.wework_userid]
            if wework_ids:
                push_learning_to_wework(wework_ids, title, content, summary)
        except Exception as e:
            pass

    return ApiResponse(data={"id": task.id}, message="学习任务已发布")


@router.get("/{task_id}", response_model=ApiResponse)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(LearningTask).filter(LearningTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # Get submission stats
    submissions = db.query(LearningSubmission).filter(LearningSubmission.task_id == task_id).all()
    completed = [s for s in submissions if s.status == "completed"]

    return ApiResponse(data={
        "id": task.id,
        "title": task.title,
        "content": task.content,
        "summary": task.summary,
        "category": task.category,
        "scheduled_date": task.scheduled_date,
        "status": task.status,
        "push_to_wework": task.push_to_wework,
        "created_at": task.created_at,
        "total_submissions": len(submissions),
        "completed_count": len(completed),
    })


@router.post("/{task_id}/submit", response_model=ApiResponse)
def submit_learning(
    task_id: int,
    notes: str = Body(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(LearningTask).filter(LearningTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    submission = db.query(LearningSubmission).filter(
        LearningSubmission.task_id == task_id,
        LearningSubmission.user_id == current_user.id,
    ).first()

    if not submission:
        submission = LearningSubmission(
            task_id=task_id,
            user_id=current_user.id,
            status="completed",
            completed_at=datetime.now(),
            notes=notes,
        )
        db.add(submission)
    else:
        submission.status = "completed"
        submission.completed_at = datetime.now()
        if notes:
            submission.notes = notes

    db.commit()
    return ApiResponse(message="学习打卡成功")


@router.get("/stats/overview", response_model=ApiResponse)
def learning_overview(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """学习统计概览"""
    today = date.today()
    week_ago = today - timedelta(days=7)

    total_tasks = db.query(LearningTask).count()
    this_week = db.query(LearningTask).filter(
        LearningTask.scheduled_date >= week_ago,
    ).count()

    my_submissions = db.query(LearningSubmission).filter(
        LearningSubmission.user_id == current_user.id,
        LearningSubmission.status == "completed",
    ).count()

    return ApiResponse(data={
        "total_tasks": total_tasks,
        "this_week": this_week,
        "my_completed": my_submissions,
        "today_task": db.query(LearningTask).filter(
            LearningTask.scheduled_date == today,
            LearningTask.status == "published",
        ).first() is not None,
    })
