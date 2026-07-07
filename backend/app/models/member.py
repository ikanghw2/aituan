from sqlalchemy import Column, Integer, String, Date, Enum as SAEnum, ForeignKey, DateTime
from app.models.base import Base, TimestampMixin
import enum


class MemberStatus(str, enum.Enum):
    ACTIVE = "active"         # 在籍
    TRANSFERRED = "transferred"  # 已转出
    GRADUATED = "graduated"   # 已毕业
    QUIT = "quit"             # 退团


class Member(Base, TimestampMixin):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    join_date = Column(Date, nullable=True, comment="入团日期")
    league_organization = Column(String(100), nullable=True, comment="所属团组织")
    status = Column(SAEnum(MemberStatus), default=MemberStatus.ACTIVE, comment="团员状态")
    notes = Column(String(500), nullable=True, comment="备注")
