from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Enum as SAEnum, ForeignKey, Integer
from app.models.base import Base, TimestampMixin
import enum


class ActivityStatus(str, enum.Enum):
    DRAFT = "draft"               # 草稿
    PENDING_REVIEW = "pending_review"  # 待审批
    APPROVED = "approved"         # 已通过
    IN_PROGRESS = "in_progress"   # 进行中
    COMPLETED = "completed"       # 已完成
    CANCELLED = "cancelled"       # 已取消


class Activity(Base, TimestampMixin):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="活动标题")
    theme = Column(String(200), nullable=True, comment="活动主题")
    description = Column(Text, nullable=True, comment="活动描述")
    location = Column(String(200), nullable=True, comment="地点")
    activity_date = Column(DateTime, nullable=False, comment="活动时间")
    deadline = Column(DateTime, nullable=True, comment="报名截止")
    max_participants = Column(Integer, nullable=True, comment="人数上限")
    plan = Column(Text, nullable=True, comment="策划方案")
    plan_ai_generated = Column(Integer, default=0, comment="策划是否AI生成")
    news_draft = Column(Text, nullable=True, comment="新闻稿")
    news_ai_generated = Column(Integer, default=0, comment="新闻稿是否AI生成")
    status = Column(SAEnum(ActivityStatus), default=ActivityStatus.DRAFT, comment="状态")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    summary = Column(Text, nullable=True, comment="活动总结")


class ActivityParticipant(Base, TimestampMixin):
    __tablename__ = "activity_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    signed_in = Column(Integer, default=0, comment="是否签到")
    signed_at = Column(DateTime, nullable=True, comment="签到时间")
