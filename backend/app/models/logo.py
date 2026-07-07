from sqlalchemy import Column, Integer, String, ForeignKey
from app.models.base import Base, TimestampMixin


class Logo(Base, TimestampMixin):
    __tablename__ = "logos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="Logo 名称")
    file_path = Column(String(500), nullable=False, comment="Logo 文件路径")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
