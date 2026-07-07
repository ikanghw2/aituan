import os
import time
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.logo import Logo
from app.api.v1.auth import get_current_user
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/logo", tags=["Logo 管理"])

UPLOAD_DIR = "uploads/logos"


@router.post("/upload", response_model=ApiResponse)
def upload_logo(
    file: UploadFile = File(...),
    name: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传学校 Logo"""
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    ext = file.filename.split(".")[-1].lower() if "." in file.filename else "png"
    if ext not in ("png", "jpg", "jpeg", "gif", "webp"):
        raise HTTPException(status_code=400, detail="仅支持 PNG/JPG/GIF/WEBP 格式")

    fname = f"{current_user.id}_{int(time.time())}.{ext}"
    fpath = os.path.join(UPLOAD_DIR, fname)
    content = file.file.read()
    with open(fpath, "wb") as f:
        f.write(content)

    if not name:
        name = file.filename or "未命名 Logo"

    logo = Logo(name=name, file_path=fpath, created_by=current_user.id)
    db.add(logo)
    db.commit()
    db.refresh(logo)

    return ApiResponse(data={
        "id": logo.id,
        "name": logo.name,
        "url": f"/{fpath}",
    }, message="Logo 上传成功")


@router.get("/list", response_model=ApiResponse)
def list_logos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取 Logo 列表"""
    logos = db.query(Logo).order_by(Logo.created_at.desc()).all()
    return ApiResponse(data=[{
        "id": l.id,
        "name": l.name,
        "url": f"/{l.file_path}",
        "created_at": l.created_at,
    } for l in logos])


@router.delete("/{logo_id}", response_model=ApiResponse)
def delete_logo(
    logo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除 Logo"""
    logo = db.query(Logo).filter(Logo.id == logo_id).first()
    if not logo:
        raise HTTPException(status_code=404, detail="Logo 不存在")

    if os.path.exists(logo.file_path):
        os.remove(logo.file_path)

    db.delete(logo)
    db.commit()
    return ApiResponse(message="Logo 已删除")
