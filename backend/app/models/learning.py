from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, ForeignKey, Date
from app.models.base import Base, TimestampMixin
import enum


class LearningStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    COMPLETED = "completed"


class SubmissionStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    EXPIRED = "expired"


class LearningTask(Base, TimestampMixin):
    __tablename__ = "learning_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="学习标题")
    content = Column(Text, nullable=False, comment="学习内容")
    summary = Column(Text, nullable=True, comment="学习摘要/AI生成")
    source_url = Column(String(500), nullable=True, comment="原文链接")
    category = Column(String(100), nullable=True, comment="分类: 政治理论/团务知识/时事政策等")
    scheduled_date = Column(Date, nullable=True, comment="计划推送日期")
    status = Column(SAEnum(LearningStatus), default=LearningStatus.DRAFT, comment="状态")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    push_to_wework = Column(Integer, default=1, comment="是否推送企业微信")


class LearningSubmission(Base, TimestampMixin):
    __tablename__ = "learning_submissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("learning_tasks.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SAEnum(SubmissionStatus), default=SubmissionStatus.PENDING, comment="完成状态")
    completed_at = Column(DateTime, nullable=True, comment="完成时间")
    notes = Column(String(500), nullable=True, comment="学习心得")
