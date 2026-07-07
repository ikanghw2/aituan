from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.ppt_template import PptTemplate
from app.api.v1.auth import get_current_user
from app.schemas.common import ApiResponse
import os
import time

router = APIRouter(prefix="/templates", tags=["PPT模板"])

TEMPLATE_DIR = "uploads/templates"


@router.get("/", response_model=ApiResponse)
def list_templates(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """列出所有 PPT 模板"""
    templates = db.query(PptTemplate).filter(PptTemplate.is_active == 1).all()
    return ApiResponse(data=[{
        "id": t.id,
        "name": t.name,
        "description": t.description,
        "category": t.category,
        "file_path": t.file_path,
        "created_at": t.created_at,
    } for t in templates])


@router.post("/upload", response_model=ApiResponse)
def upload_template(
    file: UploadFile = File(...),
    name: str = Form(""),
    description: str = Form(""),
    category: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传 PPT 模板"""
    os.makedirs(TEMPLATE_DIR, exist_ok=True)

    if not file.filename.endswith((".pptx", ".ppt")):
        raise HTTPException(status_code=400, detail="仅支持 .pptx 文件")

    file_name = f"template_{current_user.id}_{int(time.time())}.pptx"
    file_path = os.path.join(TEMPLATE_DIR, file_name)

    content = file.file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    template = PptTemplate(
        name=name or file.filename,
        description=description,
        category=category or "默认",
        file_path=file_path,
        created_by=current_user.id,
    )
    db.add(template)
    db.commit()
    db.refresh(template)

    return ApiResponse(data={
        "id": template.id,
        "name": template.name,
        "file_path": template.file_path,
    }, message="模板上传成功")


@router.delete("/{template_id}", response_model=ApiResponse)
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    template = db.query(PptTemplate).filter(PptTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    template.is_active = 0
    db.commit()
    return ApiResponse(message="模板已删除")
