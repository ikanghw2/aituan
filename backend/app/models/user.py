from sqlalchemy import Column, Integer, String, Enum as SAEnum, DateTime, Boolean
from app.models.base import Base, TimestampMixin
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"          # 团委管理员
    SECRETARY = "secretary"  # 团支书
    COMMITTEE = "committee"  # 团支委
    MEMBER = "member"        # 普通团员


class PoliticalStatus(str, enum.Enum):
    PARTY_MEMBER = "party_member"       # 中共党员
    PROBATIONARY = "probationary"       # 中共预备党员
    LEAGUE_MEMBER = "league_member"     # 共青团员
    PUBLIC = "public"                   # 群众


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(20), unique=True, nullable=False, index=True, comment="学号")
    name = Column(String(50), nullable=False, comment="姓名")
    phone = Column(String(20), nullable=True, comment="手机号")
    email = Column(String(100), nullable=True, comment="邮箱")
    class_name = Column(String(100), nullable=True, comment="班级")
    department = Column(String(100), nullable=True, comment="学院/专业")
    role = Column(SAEnum(UserRole), default=UserRole.MEMBER, comment="角色")
    political_status = Column(SAEnum(PoliticalStatus), default=PoliticalStatus.LEAGUE_MEMBER, comment="政治面貌")
    wework_userid = Column(String(100), unique=True, nullable=True, comment="企业微信用户ID")
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    avatar = Column(String(255), nullable=True, comment="头像")

    def __repr__(self):
        return f"<User(id={self.id}, name={self.name}, role={self.role})>"
