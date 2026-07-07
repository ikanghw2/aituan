from sqlalchemy import Column, Integer, String, Enum as SAEnum, ForeignKey, Date
from app.models.base import Base, TimestampMixin
import enum


class TransferStatus(str, enum.Enum):
    PENDING = "pending"           # 待审批
    APPROVED = "approved"         # 已通过
    REJECTED = "rejected"         # 已驳回
    COMPLETED = "completed"       # 已完成


class Transfer(Base, TimestampMixin):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    from_org = Column(String(100), nullable=False, comment="原组织")
    to_org = Column(String(100), nullable=False, comment="目标组织")
    reason = Column(String(500), nullable=True, comment="转接原因")
    status = Column(SAEnum(TransferStatus), default=TransferStatus.PENDING, comment="状态")
    approved_at = Column(Date, nullable=True, comment="审批日期")
    remark = Column(String(200), nullable=True, comment="备注")
