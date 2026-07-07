from sqlalchemy import Column, Integer, String, Text, ForeignKey
from app.models.base import Base, TimestampMixin


class PptTemplate(Base, TimestampMixin):
    __tablename__ = "ppt_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, comment="模板名称")
    description = Column(String(500), nullable=True, comment="描述")
    file_path = Column(String(500), nullable=False, comment="模板文件路径")
    thumbnail = Column(String(500), nullable=True, comment="缩略图")
    category = Column(String(100), nullable=True, comment="分类")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Integer, default=1)
