from sqlalchemy import Column, Integer, String, Text, ForeignKey
from app.models.base import Base, TimestampMixin


class KnowledgeDocument(Base, TimestampMixin):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="文档标题")
    doc_type = Column(String(20), default="other", comment="文档类型")
    content = Column(Text, nullable=True, comment="文档内容（提取的文本）")
    file_path = Column(String(500), nullable=True, comment="文件存储路径")
    file_size = Column(Integer, nullable=True, comment="文件大小(bytes)")
    summary = Column(Text, nullable=True, comment="AI 生成的摘要")
    tags = Column(String(500), nullable=True, comment="标签, 逗号分隔")
    category = Column(String(100), nullable=True, comment="分类")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Integer, default=1)
    dify_doc_id = Column(String(100), nullable=True, comment="Dify Dataset 中的文档 ID")
