from sqlalchemy import Column, Integer, String, Text, JSON
from app.models.base import Base, TimestampMixin


class LayoutTemplate(Base, TimestampMixin):
    __tablename__ = "layout_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(100), unique=True, nullable=False, comment="模板标识符")
    label = Column(String(200), nullable=False, comment="显示名称")
    summary = Column(String(500), nullable=True, comment="简短描述")
    category = Column(String(100), nullable=True, comment="分类")
    keywords = Column(JSON, nullable=True, comment="关键词列表")
    design_spec_content = Column(Text, nullable=False, comment="完整的 design_spec.md 内容")
    color_primary = Column(String(7), nullable=True, comment="主色 hex")
    color_secondary = Column(String(7), nullable=True, comment="辅色 hex")
    color_background = Column(String(7), nullable=True, comment="背景色 hex")
    color_text_dark = Column(String(7), nullable=True, comment="文字色 hex")
    viewbox = Column(String(20), nullable=True, comment="viewBox 如 '0 0 1280 720'")
    example_svg_paths = Column(JSON, nullable=True, comment="示例 SVG 路径字典")
    sort_order = Column(Integer, default=0, comment="排序")
    is_active = Column(Integer, default=1)