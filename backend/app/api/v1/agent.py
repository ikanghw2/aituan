import sys
from fastapi import APIRouter, Depends, HTTPException, Body, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.knowledge import KnowledgeDocument
from app.models.ppt_template import PptTemplate
from app.api.v1.auth import get_current_user
from app.schemas.common import ApiResponse
from app.services.dify_service import chat_with_dify
from app.services.knowledge_service import (
    build_knowledge_context,
    create_rag_prompt,
    create_ppt_prompt,
    create_ppt_markdown_prompt,
    create_ppt_svg_prompt,
    create_daily_learning_prompt,
)
from app.services.ppt_design.color_schemes import classify_theme, get_color_scheme
from app.services.ppt_design.post_processor import post_process_svg_file
from app.services.ppt_design.svg_validator import validate_svg_file, print_validation_report
from app.services.ppt_service import create_ppt_from_json, parse_ai_ppt_response
from app.services.image_ppt_service import images_to_pptx
import json
import os
import re
import time

router = APIRouter(prefix="/agent", tags=["AI Agent"])


@router.post("/chat", response_model=ApiResponse)
def agent_chat(
    question: str = Body(..., embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """基于 Dify 知识库的 Agent 智能问答"""
    try:
        answer = chat_with_dify(question, user_id=str(current_user.id))
        return ApiResponse(data={"answer": answer, "sources": []})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dify 问答失败: {str(e)}")


@router.post("/generate-ppt", response_model=ApiResponse)
def generate_ppt(
    theme: str = Body(...),
    requirements: str = Body(""),
    layout_template_id: int = Body(0),
    logo_id: int = Body(0),
    page_count: int = Body(8),
    outline: dict = Body(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """生成 PPT（支持模板选择、Logo 叠加、直接生成）。"""
    docs = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.is_active == 1,
    ).order_by(KnowledgeDocument.created_at.desc()).limit(5).all()

    doc_list = [{"title": d.title, "content": d.content or "", "summary": d.summary or ""} for d in docs]
    context = build_knowledge_context(doc_list)

    # --- Template lookup ---
    template_design_spec = ""
    template_viewbox = ""
    if layout_template_id > 0:
        from app.models.layout_template import LayoutTemplate
        tmpl = db.query(LayoutTemplate).filter(
            LayoutTemplate.id == layout_template_id,
            LayoutTemplate.is_active == 1
        ).first()
        if tmpl:
            template_design_spec = tmpl.design_spec_content or ""
            template_viewbox = tmpl.viewbox or ""

    # --- Outline processing (optional) ---
    outline_text = ""
    if outline and outline.get("pages"):
        page_lines = []
        for idx, p in enumerate(outline["pages"]):
            title = p.get("title", "")
            points = p.get("points") or p.get("content") or []
            if isinstance(points, str):
                points = [line.strip() for line in points.splitlines() if line.strip()]
            line = f"第{idx+1}页 - {title}"
            if points:
                line += "\n" + "\n".join(f"  · {pt}" for pt in points[:5])
            page_lines.append(line)
        outline_text = (
            "以下大纲供参考（页面主题和关键词），请根据内容逻辑需要适当展开、合并或调整顺序，"
            "不要被大纲条目限制：\n\n" + "\n\n".join(page_lines)
        )
        page_count = len(outline.get("pages", [page_count]))
    else:
        page_count = max(5, min(10, page_count))

    query = create_ppt_svg_prompt(
        theme=theme,
        knowledge_context=context,
        requirements=requirements,
        outline_text=outline_text,
        page_count=page_count,
        template_design_spec=template_design_spec,
        template_viewbox=template_viewbox,
    )

    try:
        ai_response = chat_with_dify(query, user_id=str(current_user.id), app_type="ppt", timeout=300)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 生成失败: {str(e)}")

    title = theme
    os.makedirs("uploads/ppt", exist_ok=True)
    svg_dir = f"uploads/ppt/svg_{current_user.id}_{int(time.time())}"
    os.makedirs(svg_dir, exist_ok=True)

    # Split SVG pages by <hr class="slide">
    ai_response_clean = re.sub(r'```svg\s*', '', ai_response)
    ai_response_clean = re.sub(r'```\s*', '', ai_response_clean)
    svg_pages = re.split(r'<hr[^>]*class="slide"[^>]*>', ai_response_clean)
    svg_files = []
    for i, svg_content in enumerate(svg_pages):
        svg_content = svg_content.strip()
        if not svg_content:
            continue
        if i == 0:
            m = re.search(r'<text[^>]*>([^<]+)', svg_content)
            if m:
                title = m.group(1).strip()
        if '<svg' not in svg_content:
            viewbox = template_viewbox or "0 0 1920 1080"
            svg_content = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}">\n{svg_content}\n</svg>'
        has_text = '<text' in svg_content
        has_path = '<path' in svg_content
        has_shapes = '<rect' in svg_content or '<circle' in svg_content or '<ellipse' in svg_content or '<g' in svg_content
        if not has_text and not has_path and not has_shapes:
            print(f"[warn] Skipping blank slide {i+1}: no content detected")
            continue
        fp = os.path.join(svg_dir, f"slide_{i+1:02d}.svg")
        with open(fp, "w", encoding="utf-8") as f:
            f.write(svg_content)
        svg_files.append(fp)

    if not svg_files:
        raise RuntimeError("AI 没有生成有效的 SVG 内容")

    # Post-process SVGs
    try:
        from pathlib import Path as _Path
        icons_dir = _Path(__file__).parent.parent.parent / "services" / "ppt_design" / "icons"
        for svg_fp in svg_files:
            _, msgs = post_process_svg_file(svg_fp, icons_dir if icons_dir.exists() else None)
        print(f"[post-process] Done for {len(svg_files)} files")
    except Exception as e:
        print(f"[post-process] Warning: {e}")

    # Validate SVGs
    try:
        from app.services.ppt_design.svg_validator import validate_svg_file as _validate
        for svg_fp in svg_files:
            is_valid, warnings = _validate(svg_fp)
            if not is_valid:
                print(f"[validate] Warning: {svg_fp}: {warnings}")
    except Exception as e:
        print(f"[validate] Warning: {e}")

    output_file = f"uploads/ppt/{current_user.id}_{theme[:20]}_{int(time.time())}.pptx"

    try:
        from pathlib import Path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../services"))
        from svg_to_pptx.pptx_builder import create_pptx_with_native_svg
        svg_paths = [Path(f) for f in svg_files]
        create_pptx_with_native_svg(svg_paths, Path(output_file))

        # Logo overlay
        if logo_id > 0:
            from app.models.logo import Logo as LogoModel
            logo = db.query(LogoModel).filter(LogoModel.id == logo_id).first()
            if logo and os.path.exists(logo.file_path):
                from app.services.ppt_service import overlay_logo_on_pptx
                overlay_logo_on_pptx(output_file, logo.file_path)

        return ApiResponse(data={
            "file_path": output_file,
            "file_name": f"{theme[:30]}.pptx",
            "page_count": len(svg_files),
            "title": title,
        }, message="PPT 生成成功")
    except Exception as e:
        import traceback; traceback.print_exc()
        return ApiResponse(data={
            "file_path": None,
            "error": str(e),
        }, message="PPT 内容已生成（文件创建失败）")


@router.post("/generate-ppt-image", response_model=ApiResponse)
def generate_ppt_image(
    theme: str = Body(...),
    requirements: str = Body(""),
    style: str = Body(""),
    presenter: str = Body(""),
    date: str = Body(""),
    page_count: int = Body(8),
    preview_only: bool = Body(False),
    logo_id: int = Body(0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """使用 gpt-image-2 生成 PPT 图片。preview_only=True 预览，False 逐页生成。"""
    docs = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.is_active == 1,
    ).order_by(KnowledgeDocument.created_at.desc()).limit(5).all()

    doc_list = [{"title": d.title, "content": d.content or "", "summary": d.summary or ""} for d in docs]
    context = build_knowledge_context(doc_list)
    page_count = max(5, min(15, page_count))
    prompt = create_ppt_prompt(theme, context, requirements, page_count=page_count)

    try:
        ai_response = chat_with_dify(prompt, user_id=str(current_user.id), app_type="ppt")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 内容生成失败: {str(e)}")

    ppt_data = parse_ai_ppt_response(ai_response)
    subtitle = ppt_data.get("subtitle", "")
    footer = presenter or current_user.name or current_user.username
    if date:
        footer += f" / {date}"
    pages = ppt_data.get("pages", [])
    content_pages = [p for p in pages if p.get("type") != "cover"]

    from app.services.image_ppt_service import OUTPUT_DIR

    safe_title = re.sub(r'[\\/:*?"<>|]', '', theme)[:30]
    session_dir = os.path.join(OUTPUT_DIR, f"{safe_title}_{int(time.time())}")
    os.makedirs(session_dir, exist_ok=True)

    # 查询 Logo
    logo_path = ""
    if logo_id > 0:
        from app.models.logo import Logo as LogoModel
        logo = db.query(LogoModel).filter(LogoModel.id == logo_id).first()
        if logo and os.path.exists(logo.file_path):
            logo_path = logo.file_path

    if preview_only:
        from app.services.image_ppt_service import generate_preview_image
        try:
            preview_path = generate_preview_image(theme, subtitle, footer, content_pages, style, session_dir)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"预览生成失败: {str(e)}")
        try:
            with open(os.path.join(session_dir, "ppt_data.json"), "w", encoding="utf-8") as f:
                json.dump(ppt_data, f, ensure_ascii=False)
        except Exception:
            pass
        return ApiResponse(data={
            "output_dir": session_dir,
            "preview_path": preview_path,
            "ppt_data": ppt_data,
            "page_count": len(content_pages) + 1,
        }, message="预览已生成")

    # 完整模式：每页单独生成
    from PIL import Image
    from io import BytesIO
    from app.services.image_ppt_service import _slide_prompt, generate_single_image, _resize_to_slide, overlay_logo, SLIDE_W, SLIDE_H

    all_pages_list = [{"type": "cover", "title": theme, "content": subtitle}] + content_pages
    total = len(all_pages_list)
    all_images = []

    _write_progress_file(session_dir, 0, total)

    for idx, page in enumerate(all_pages_list):
        try:
            p = _slide_prompt(page, style)
            img_data = generate_single_image(p)
            img = Image.open(BytesIO(img_data))
            img = _resize_to_slide(img)
            if logo_path:
                img = overlay_logo(img, logo_path)
            if img.mode == "RGBA":
                bg = Image.new("RGB", img.size, (255, 255, 255))
                bg.paste(img, mask=img.split()[3])
                img = bg
            fname = f"slide_{idx+1:02d}.png"
            img.save(os.path.join(session_dir, fname))
            all_images.append(img)
        except Exception:
            blank = Image.new("RGB", (SLIDE_W, SLIDE_H), (255, 255, 255))
            blank.save(os.path.join(session_dir, f"slide_{idx+1:02d}.png"))
            all_images.append(blank)
        _write_progress_file(session_dir, idx + 1, total)

    canvas = Image.new("RGB", (SLIDE_W, SLIDE_H * total), (255, 255, 255))
    for i, img in enumerate(all_images):
        canvas.paste(img, (0, i * SLIDE_H))
    canvas.save(os.path.join(session_dir, "all_slides.png"))

    try:
        with open(os.path.join(session_dir, "ppt_data.json"), "w", encoding="utf-8") as f:
            json.dump(ppt_data, f, ensure_ascii=False)
    except Exception:
        pass

    result = {
        "output_dir": session_dir,
        "cover_path": os.path.join(session_dir, "slide_01.png"),
        "content_path": os.path.join(session_dir, "all_slides.png"),
        "page_count": total,
        "content_page_count": total - 1,
        "ppt_data": ppt_data,
    }
    _write_progress_file(session_dir, total, total, done=True)
    return ApiResponse(data=result, message=f"PPT 图片生成成功，共 {total} 页")


def _write_progress_file(session_dir, current, total, done=False):
    try:
        with open(os.path.join(session_dir, "progress.json"), "w") as f:
            json.dump({"current": current, "total": total, "done": done}, f)
    except Exception:
        pass


@router.get("/generate-progress", response_model=ApiResponse)
def get_generate_progress(
    dir: str = Query(...),
    current_user: User = Depends(get_current_user),
):
    """轮询获取 PPT 生成进度"""
    from app.services.image_ppt_service import OUTPUT_DIR
    progress_path = os.path.join(OUTPUT_DIR, dir, "progress.json")
    if not os.path.exists(progress_path):
        return ApiResponse(data={"current": 0, "total": 0, "done": False})
    with open(progress_path, "r") as f:
        data = json.load(f)
    return ApiResponse(data=data)


@router.post("/preview-ppt", response_model=ApiResponse)
def preview_ppt(
    theme: str = Body(...),
    requirements: str = Body(""),
    page_count: int = Body(8),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """生成 PPT 大纲预览。"""
    docs = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.is_active == 1,
    ).order_by(KnowledgeDocument.created_at.desc()).limit(5).all()
    doc_list = [{"title": d.title, "content": d.content or "", "summary": d.summary or ""} for d in docs]
    context = build_knowledge_context(doc_list)
    page_count = max(5, min(10, page_count))
    prompt = (
        f"请根据以下知识库内容，为主题《{theme}》生成 {page_count} 页 PPT 大纲。\n"
        f"要求：{requirements if requirements else '无'}\n\n"
        f"知识库内容：\n{context}\n\n"
        "输出格式要求：\n"
        "第一行写封面标题。\n"
        "第二行写封面副标题或简短说明。\n"
        "后续每页用 Markdown 二级标题格式输出，例如：## 页面标题。\n"
        "每页标题后先写一段简短的内容描述（说明该页的核心观点和逻辑），"
        "然后在下一行列 2-4 个要点。\n"
        "要点用 - 开头。\n"
        "最后一页是结束页（标题如：谢谢/总结/行动号召等），同样先写内容描述再列要点。\n"
        "最后一页用 ## 标题 格式。\n"
        "只输出大纲，不要输出 SVG、HTML、JSON 或解释说明。"
    )

    fallback_titles = [
        "封面",
        "活动背景与意义",
        "目标任务",
        "重点内容",
        "实施安排",
        "互动环节",
        "成果展示",
        "总结展望",
        "行动倡议",
        "结束页",
    ]

    def build_fallback_pages():
        return [
            {
                "type": "cover" if idx == 0 else "end" if idx == page_count - 1 else "content",
                "title": theme if idx == 0 else fallback_titles[idx] if idx < len(fallback_titles) else f"第{idx + 1}页",
                "content": "",
                "points": [],
            }
            for idx in range(page_count)
        ]

    try:
        ai_response = chat_with_dify(prompt, user_id=str(current_user.id), app_type="chat")
    except Exception:
        pages = build_fallback_pages()
        return ApiResponse(data={
            "ppt_data": {
                "title": theme,
                "pages": pages,
            },
            "page_count": len(pages),
        }, message="已生成基础大纲")

    lines = [line.strip() for line in ai_response.splitlines() if line.strip()]
    pages = []
    current_page = None
    for idx, line in enumerate(lines):
        # First non-empty line is cover title
        if idx == 0:
            cover_title = re.sub(r"^[#\-\d\.、\s]+", "", line).strip()
            if cover_title:
                current_page = {"type": "cover", "title": cover_title, "content": "", "points": []}
                pages.append(current_page)
            continue
        # Markdown heading → new page
        heading_match = re.match(r"^#{1,3}\s+(.+)$", line)
        if heading_match:
            title = heading_match.group(1).strip()
            if not any(page.get("title") == title for page in pages):
                current_page = {"type": "content", "title": title, "content": "", "points": []}
                pages.append(current_page)
            continue
        # Bullet points
        bullet_match = re.match(r"^[\-\*•]\s+(.+)$", line)
        if bullet_match and current_page:
            current_page["points"].append(bullet_match.group(1).strip())
            continue
        # Numbered line as heading
        if not current_page and re.match(r"^(第\s*\d+\s*[页部分章节]|\d+[\.、])", line):
            title = re.sub(r"^(第\s*\d+\s*[页部分章节][：:、\s]*|\d+[\.、]\s*)", "", line).strip()
            current_page = {"type": "content", "title": title, "content": "", "points": []}
            pages.append(current_page)
            continue
        # Regular text → content of current page
        if current_page:
            current_page["content"] += line + "\n"

    # Assign types: first=cover, last=end
    if len(pages) > 1:
        pages[0]["type"] = "cover"
        pages[-1]["type"] = "end"
    for page in pages:
        page["content"] = page["content"].strip()

    if not pages:
        pages = build_fallback_pages()
    pages = pages[:page_count]

    return ApiResponse(data={
        "ppt_data": {
            "title": theme,
            "pages": pages,
        },
        "page_count": len(pages),
    }, message="大纲预览已生成")


@router.post("/generate-ppt-from-images", response_model=ApiResponse)
def generate_ppt_from_images(
    output_dir: str = Body(...),
    page_count: int = Body(...),
    current_user: User = Depends(get_current_user),
):
    """将已生成的单页幻灯片图片生成 PPTX 文件。"""
    if not os.path.exists(os.path.join(output_dir, "slide_01.png")):
        raise HTTPException(status_code=400, detail="PPT 图片不存在，请先生成图片")

    try:
        split_dir = os.path.join(output_dir, "slides")
        os.makedirs(split_dir, exist_ok=True)
        import shutil
        all_files = []
        for i in range(page_count):
            src = os.path.join(output_dir, f"slide_{i+1:02d}.png")
            if os.path.exists(src):
                dst = os.path.join(split_dir, f"slide_{i:02d}.png")
                shutil.copy2(src, dst)
                all_files.append(f"slide_{i:02d}.png")

        pages_data = []
        ppt_data_path = os.path.join(output_dir, "ppt_data.json")
        if os.path.exists(ppt_data_path):
            with open(ppt_data_path, "r", encoding="utf-8") as f:
                ppt_data = json.load(f)
                pages_data = ppt_data.get("pages", [])

        os.makedirs("uploads/ppt", exist_ok=True)
        pptx_path = f"uploads/ppt/image_{current_user.id}_{int(time.time())}.pptx"
        images_to_pptx(split_dir, all_files, pptx_path, pages_data=pages_data)

        return ApiResponse(data={
            "pptx_path": pptx_path,
            "split_files": all_files,
            "page_count": len(all_files),
        }, message="PPT 文件生成成功！")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PPT 生成失败: {str(e)}")


@router.post("/generate-learning", response_model=ApiResponse)
def generate_learning(
    category: str = Body(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """AI 生成每日一学内容"""
    from app.services.knowledge_service import create_daily_learning_prompt
    prompt = create_daily_learning_prompt(category)

    try:
        ai_response = chat_with_dify(prompt, user_id=str(current_user.id), app_type="learning")
        start = ai_response.find("{")
        end = ai_response.rfind("}") + 1
        if start >= 0 and end > start:
            data = json.loads(ai_response[start:end])
        else:
            data = {"title": "每日一学", "content": ai_response[:500], "category": category}
        return ApiResponse(data=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")
