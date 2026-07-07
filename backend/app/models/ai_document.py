from sqlalchemy import Column, Integer, String, Text, Enum as SAEnum, ForeignKey
from app.models.base import Base, TimestampMixin
import enum


class AiDocumentType(str, enum.Enum):
    NEWS = "news"               # 新闻稿
    MEETING_MINUTES = "minutes" # 会议纪要
    ACTIVITY_PLAN = "plan"      # 活动策划
    WORK_SUMMARY = "summary"    # 工作总结
    RECOMMENDATION = "recommend" # 推优意见


class AiDocument(Base, TimestampMixin):
    __tablename__ = "ai_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(SAEnum(AiDocumentType), nullable=False, comment="文档类型")
    title = Column(String(200), nullable=True, comment="文档标题")
    input_params = Column(Text, nullable=True, comment="输入参数（JSON）")
    output = Column(Text, nullable=True, comment="AI 生成内容")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source_id = Column(Integer, nullable=True, comment="关联业务ID，如活动ID")
    source_type = Column(String(50), nullable=True, comment="关联业务类型")
