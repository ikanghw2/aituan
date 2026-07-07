"""布局模板注册服务 - 从 ppt-master 同步模板到数据库"""
import json
import os
import re
from pathlib import Path
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.layout_template import LayoutTemplate

# ppt-master 模板目录路径
# 开发环境: repo-root/output/ppt-master/templates/layouts/
# Docker: /app/output/ppt-master/templates/layouts/ 或 uploads/ppt-master/templates/layouts/
_POSSIBLE_PATHS = [
    Path(__file__).parent.parent.parent.parent.parent / "output" / "ppt-master" / "templates" / "layouts",
    Path("/app/output/ppt-master/templates/layouts"),
    Path("uploads/ppt-master/templates/layouts"),
]


def _extract_hex_colors(text: str) -> dict:
    """从 design_spec.md 中提取颜色值"""
    colors = {}
    patterns = [
        (r'Government\s*Red.*?`(#[\da-fA-F]{3,8})`', 'color_primary'),
        (r'(?:Primary\s*Text|Body\s*text|标题).*?`(#[\da-fA-F]{3,8})`', 'color_text_dark'),
        (r'Background\s*(?:White)?.*?`(#[\da-fA-F]{3,8})`', 'color_background'),
    ]
    for pattern, key in patterns:
        m = re.search(pattern, text, re.DOTALL)
        if m:
            colors[key] = m.group(1)

    if not colors.get('color_primary'):
        m = re.search(r'\*\*Primary\s*(?:Color)?\*\*.*?`(#[\da-fA-F]{3,8})`', text, re.DOTALL)
        if m:
            colors['color_primary'] = m.group(1)
    if not colors.get('color_primary'):
        m = re.search(r'(?:主色|Primary)[^#]*?(#[\da-fA-F]{3,8})', text)
        if m:
            colors['color_primary'] = m.group(1)
    if not colors.get('color_text_dark'):
        m = re.search(r'(?:文字|Text)[^#]*?(#[\da-fA-F]{3,8})', text)
        if m:
            colors['color_text_dark'] = m.group(1)
    if not colors.get('color_background'):
        m = re.search(r'(?:背景|Background)[^#]*?(#[\da-fA-F]{3,8})', text)
        if m:
            colors['color_background'] = m.group(1)

    # Secondary
    for pattern in [
        r'(?:辅助|Secondary|辅色)[^#]*?(#[\da-fA-F]{3,8})',
        r'\*\*Secondary\s*(?:Color)?\*\*.*?`(#[\da-fA-F]{3,8})`',
    ]:
        m = re.search(pattern, text, re.DOTALL)
        if m:
            colors['color_secondary'] = m.group(1)
            break

    return colors


def _extract_viewbox(text: str) -> str:
    """从 design_spec.md 中提取 viewBox"""
    m = re.search(r'viewBox[`\s]*\d+\s+\d+\s+(\d+)\s+(\d+)', text)
    if m:
        return f"0 0 {m.group(1)} {m.group(2)}"
    m = re.search(r'viewBox.*?0\s+0\s+([\d.]+)\s+([\d.]+)', text)
    if m:
        return f"0 0 {m.group(1)} {m.group(2)}"
    return "0 0 1920 1080"


def sync_layout_templates(db: Session, templates_dir: Optional[Path] = None) -> int:
    """从 ppt-master 目录同步所有布局模板到数据库"""
    layouts_dir = templates_dir
    if not layouts_dir:
        for p in _POSSIBLE_PATHS:
            if p.exists():
                layouts_dir = p
                break
    if not layouts_dir or not layouts_dir.exists():
        print(f"[layout-template] Templates directory not found, checked: {[str(p) for p in _POSSIBLE_PATHS]}")
        return 0

    index_path = layouts_dir / "layouts_index.json"
    if not index_path.exists():
        print(f"[layout-template] Index file not found: {index_path}")
        return 0

    with open(index_path, "r", encoding="utf-8") as f:
        index_data = json.load(f)

    count = 0
    for slug, meta in index_data.items():
        tmpl_dir = layouts_dir / slug
        spec_path = tmpl_dir / "design_spec.md"
        if not spec_path.exists():
            print(f"[layout-template] Skipping {slug}: no design_spec.md")
            continue

        spec_content = spec_path.read_text(encoding="utf-8")

        # Determine category
        category = None
        keywords = meta.get("keywords", [])
        kw_lower = [k.lower() for k in keywords]
        if any(k in kw_lower for k in ["government", "party", "authoritative", "government affairs"]):
            category = "government"
        elif any(k in kw_lower for k in ["academic", "defense", "thesis", "research", "答辩", "学术"]):
            category = "academic"
        elif any(k in kw_lower for k in ["medical", "hospital", "psychology", "healing"]):
            category = "professional"
        elif any(k in kw_lower for k in ["tech", "technology", "ai", "digital", "科技"]):
            category = "tech"
        elif any(k in kw_lower for k in ["business", "consulting", "enterprise", "corporate", "finance"]):
            category = "business"
        elif any(k in kw_lower for k in ["university", "college"]):
            category = "academic"
        elif any(k in kw_lower for k in ["pixel", "retro", "cyberpunk"]):
            category = "special"

        # Extract colors and viewBox
        colors = _extract_hex_colors(spec_content)
        viewbox = _extract_viewbox(spec_content)

        # Build example SVG paths
        pages = meta.get("pages", [])
        svg_paths = {}
        for p in pages:
            svg_file = tmpl_dir / f"{p}.svg"
            if svg_file.exists():
                svg_paths[p] = f"{slug}/{p}.svg"

        existing = db.query(LayoutTemplate).filter(LayoutTemplate.slug == slug).first()
        if existing:
            existing.label = meta.get("label", existing.label)
            existing.summary = meta.get("summary", existing.summary)
            existing.category = category or existing.category
            existing.keywords = keywords
            existing.design_spec_content = spec_content
            existing.color_primary = colors.get("color_primary", existing.color_primary)
            existing.color_secondary = colors.get("color_secondary", existing.color_secondary)
            existing.color_background = colors.get("color_background", existing.color_background)
            existing.color_text_dark = colors.get("color_text_dark", existing.color_text_dark)
            existing.viewbox = viewbox
            existing.example_svg_paths = svg_paths
            existing.is_active = 1
        else:
            tmpl = LayoutTemplate(
                slug=slug,
                label=meta.get("label", slug),
                summary=meta.get("summary"),
                category=category,
                keywords=keywords,
                design_spec_content=spec_content,
                color_primary=colors.get("color_primary"),
                color_secondary=colors.get("color_secondary"),
                color_background=colors.get("color_background"),
                color_text_dark=colors.get("color_text_dark"),
                viewbox=viewbox,
                example_svg_paths=svg_paths,
                sort_order=count,
                is_active=1,
            )
            db.add(tmpl)
        count += 1

    db.commit()
    print(f"[layout-template] Synced {count} templates")
    return count


def get_active_templates(db: Session) -> List[LayoutTemplate]:
    """获取所有活跃模板"""
    return db.query(LayoutTemplate).filter(
        LayoutTemplate.is_active == 1
    ).order_by(LayoutTemplate.sort_order).all()


def get_template_by_id(db: Session, template_id: int) -> Optional[LayoutTemplate]:
    """按 ID 获取模板"""
    return db.query(LayoutTemplate).filter(
        LayoutTemplate.id == template_id,
        LayoutTemplate.is_active == 1
    ).first()