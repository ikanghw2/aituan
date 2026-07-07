from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
import pandas as pd
import io
from app.core.database import get_db
from app.models.user import User
from app.models.member import Member
from app.models.dues import Due
from app.schemas.member import MemberCreate, MemberUpdate, MemberResponse
from app.schemas.dues import DueCreate, DueUpdate, DueResponse
from app.schemas.common import ApiResponse, PaginatedResponse
from app.api.v1.auth import get_current_user

router = APIRouter(prefix="/members", tags=["团员管理"])


@router.get("/", response_model=ApiResponse[PaginatedResponse])
def list_members(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    class_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(User)
    if keyword:
        query = query.filter(
            or_(User.name.like(f"%{keyword}%"), User.student_id.like(f"%{keyword}%"))
        )
    if class_name:
        query = query.filter(User.class_name == class_name)
    if status:
        query = query.join(Member).filter(Member.status == status)

    total = query.count()
    users = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for user in users:
        member = db.query(Member).filter(Member.user_id == user.id).first()
        user_data = UserResponse.from_orm(user)
        item = {
            **user_data.dict(),
            "member_status": member.status if member else None,
            "join_date": member.join_date if member else None,
        }
        items.append(item)

    return ApiResponse(data=PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    ))


@router.get("/{user_id}", response_model=ApiResponse)
def get_member(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    member = db.query(Member).filter(Member.user_id == user_id).first()
    return ApiResponse(data={
        "user": UserResponse.from_orm(user),
        "member": MemberResponse.from_orm(member) if member else None,
    })


@router.put("/{user_id}", response_model=ApiResponse[MemberResponse])
def update_member(user_id: int, data: MemberUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    member = db.query(Member).filter(Member.user_id == user_id).first()
    if not member:
        member = Member(user_id=user_id)
        db.add(member)
    for key, value in data.dict(exclude_none=True).items():
        setattr(member, key, value)
    db.commit()
    db.refresh(member)
    return ApiResponse(data=MemberResponse.from_orm(member))


@router.put("/{user_id}/wework-id", response_model=ApiResponse)
def update_wework_id(
    user_id: int,
    wework_userid: str = Body(..., embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新团员的企业微信 UserID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.wework_userid = wework_userid
    db.commit()
    return ApiResponse(message="企业微信 ID 已更新")


@router.post("/import", response_model=ApiResponse)
def import_members(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """从 Excel 导入团员信息"""
    content = file.file.read()
    df = pd.read_excel(io.BytesIO(content))
    imported = 0
    for _, row in df.iterrows():
        existing = db.query(User).filter(User.student_id == str(row["学号"])).first()
        if not existing:
            from app.core.security import get_password_hash
            user = User(
                student_id=str(row["学号"]),
                name=row["姓名"],
                class_name=row.get("班级"),
                department=row.get("学院"),
                hashed_password=get_password_hash(str(row["学号"])),  # 默认密码为学号
            )
            db.add(user)
            db.flush()
            member = Member(user_id=user.id, join_date=row.get("入团日期"))
            db.add(member)
            imported += 1
    db.commit()
    return ApiResponse(message=f"成功导入 {imported} 名团员信息")


@router.get("/export", response_model=ApiResponse)
def export_members(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """导出团员信息为 Excel"""
    users = db.query(User).all()
    data = []
    for user in users:
        member = db.query(Member).filter(Member.user_id == user.id).first()
        data.append({
            "学号": user.student_id,
            "姓名": user.name,
            "班级": user.class_name,
            "学院": user.department,
            "政治面貌": user.political_status.value if user.political_status else "",
            "入团日期": member.join_date if member else "",
            "状态": member.status.value if member else "",
        })
    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="团员信息")
    return ApiResponse(data=output.getvalue())


# Dues management
@router.get("/{user_id}/dues", response_model=ApiResponse)
def list_dues(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    dues = db.query(Due).filter(Due.user_id == user_id).all()
    return ApiResponse(data=[DueResponse.from_orm(d) for d in dues])


@router.post("/dues", response_model=ApiResponse[DueResponse])
def create_due(data: DueCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    due = Due(**data.dict())
    db.add(due)
    db.commit()
    db.refresh(due)
    return ApiResponse(data=DueResponse.from_orm(due))


@router.put("/dues/{due_id}", response_model=ApiResponse[DueResponse])
def update_due(due_id: int, data: DueUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    due = db.query(Due).filter(Due.id == due_id).first()
    if not due:
        raise HTTPException(status_code=404, detail="团费记录不存在")
    for key, value in data.dict(exclude_none=True).items():
        setattr(due, key, value)
    db.commit()
    db.refresh(due)
    return ApiResponse(data=DueResponse.from_orm(due))


# Add UserResponse import for the members list
from app.schemas.user import UserResponse
