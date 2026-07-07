from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SAEnum, ForeignKey
from app.models.base import Base, TimestampMixin
import enum


class NotificationChannel(str, enum.Enum):
    WEWORK_APP = "wework_app"       # 企业微信应用消息
    WEWORK_BOT = "wework_bot"       # 企业微信群机器人
    SMS = "sms"                     # 短信


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"       # 待发送
    SENT = "sent"             # 已发送
    FAILED = "failed"         # 发送失败


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="通知标题")
    content = Column(Text, nullable=False, comment="通知内容")
    channel = Column(SAEnum(NotificationChannel), default=NotificationChannel.WEWORK_APP, comment="发送渠道")
    target_type = Column(String(50), nullable=False, comment="目标类型: all/class/user")
    target_ids = Column(Text, nullable=True, comment="目标ID列表，逗号分隔")
    status = Column(SAEnum(NotificationStatus), default=NotificationStatus.PENDING, comment="发送状态")
    sent_at = Column(DateTime, nullable=True, comment="发送时间")
    template_type = Column(String(50), nullable=True, comment="模板类型")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    msg_id = Column(String(100), nullable=True, comment="企业微信消息ID，用于回执")
