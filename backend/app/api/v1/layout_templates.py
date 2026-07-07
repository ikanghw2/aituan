"""布局模板 API 端点"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.common import ApiResponse
from app.services.layout_template_service import get_active_templates, get_template_by_id

router = APIRouter(prefix="/layout-templates", tags=["Layout Templates"])


@router.get("/", response_model=ApiResponse)
def list_layout_templates(db: Session = Depends(get_db)):
    """获取所有布局模板列表"""
    templates = get_active_templates(db)
    data = []
    for t in templates:
        data.append({
            "id": t.id,
            "slug": t.slug,
            "label": t.label,
            "summary": t.summary,
            "category": t.category,
            "keywords": t.keywords,
            "color_primary": t.color_primary,
            "color_secondary": t.color_secondary,
            "color_background": t.color_background,
            "color_text_dark": t.color_text_dark,
            "viewbox": t.viewbox,
            "example_svg_paths": t.example_svg_paths,
            "sort_order": t.sort_order,
        })
    return ApiResponse(data=data)


@router.get("/{template_id}", response_model=ApiResponse)
def get_layout_template(template_id: int, db: Session = Depends(get_db)):
    """获取单个模板详情（含 design_spec_content）"""
    tmpl = get_template_by_id(db, template_id)
    if not tmpl:
        raise HTTPException(status_code=404, detail="模板不存在")
    return ApiResponse(data={
        "id": tmpl.id,
        "slug": tmpl.slug,
        "label": tmpl.label,
        "summary": tmpl.summary,
        "category": tmpl.category,
        "keywords": tmpl.keywords,
        "design_spec_content": tmpl.design_spec_content,
        "color_primary": tmpl.color_primary,
        "color_secondary": tmpl.color_secondary,
        "color_background": tmpl.color_background,
        "color_text_dark": tmpl.color_text_dark,
        "viewbox": tmpl.viewbox,
        "example_svg_paths": tmpl.example_svg_paths,
    })