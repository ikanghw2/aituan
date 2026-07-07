from sqlalchemy import Column, Integer, String, Float, Date, Enum as SAEnum, ForeignKey, Boolean
from app.models.base import Base, TimestampMixin
import enum


class DueStatus(str, enum.Enum):
    PENDING = "pending"       # 待缴纳
    PAID = "paid"             # 已缴纳
    OVERDUE = "overdue"       # 逾期


class Due(Base, TimestampMixin):
    __tablename__ = "dues"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    period = Column(String(20), nullable=False, comment="团费周期，如 2025-Q1")
    amount = Column(Float, nullable=False, default=0.2, comment="应缴金额")
    paid_amount = Column(Float, nullable=True, default=0, comment="实缴金额")
    paid_at = Column(Date, nullable=True, comment="缴费日期")
    status = Column(SAEnum(DueStatus), default=DueStatus.PENDING, comment="状态")
    remark = Column(String(200), nullable=True, comment="备注")
