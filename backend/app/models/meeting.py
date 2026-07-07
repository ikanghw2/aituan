from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Enum as SAEnum, ForeignKey, Boolean
from app.models.base import Base, TimestampMixin
import enum


class MeetingType(str, enum.Enum):
    BRANCH_GENERAL = "branch_general"       # 支部大会
    BRANCH_COMMITTEE = "branch_committee"   # 支委会
    GROUP_MEETING = "group_meeting"         # 团小组会
    LEAGUE_CLASS = "league_class"           # 团课
    ORGANIZATION_LIFE = "organization_life" # 组织生活会


class MeetingStatus(str, enum.Enum):
    DRAFT = "draft"           # 草稿
    PUBLISHED = "published"   # 已发布
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"   # 已完成
    CANCELLED = "cancelled"   # 已取消


class Meeting(Base, TimestampMixin):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(SAEnum(MeetingType), nullable=False, comment="会议类型")
    title = Column(String(200), nullable=False, comment="会议标题")
    agenda = Column(Text, nullable=True, comment="议程")
    content = Column(Text, nullable=True, comment="会议内容/记录")
    minutes = Column(Text, nullable=True, comment="会议纪要（AI 生成）")
    location = Column(String(200), nullable=True, comment="地点")
    meeting_date = Column(DateTime, nullable=False, comment="会议时间")
    status = Column(SAEnum(MeetingStatus), default=MeetingStatus.DRAFT, comment="状态")
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="组织者")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    summary = Column(Text, nullable=True, comment="AI 总结")


class MeetingAttendee(Base, TimestampMixin):
    __tablename__ = "meeting_attendees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    signed_in = Column(Boolean, default=False, comment="是否签到")
    signed_at = Column(DateTime, nullable=True, comment="签到时间")
