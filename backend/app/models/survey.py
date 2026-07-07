from app.models.base import Base, TimestampMixin
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON


class SurveyResponse(Base, TimestampMixin):
    __tablename__ = "survey_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # === Step 1: Basic Info ===
    grade_level = Column(String(20), nullable=True, comment="年级")
    major_category = Column(String(30), nullable=True, comment="专业类别")
    tenure = Column(String(20), nullable=True, comment="任职时长")

    # === Step 2: Weekly Hours ===
    weekly_doc_hours = Column(String(20), nullable=True, comment="文书撰写周均时间")
    weekly_notification_hours = Column(String(20), nullable=True, comment="通知周均时间")
    weekly_data_hours = Column(String(20), nullable=True, comment="数据管理周均时间")
    weekly_activity_hours = Column(String(20), nullable=True, comment="活动组织周均时间")
    weekly_ppt_hours = Column(String(20), nullable=True, comment="PPT周均时间")
    weekly_total_hours = Column(String(20), nullable=True, comment="总计周均时间")

    # === Step 3: School Platform Status ===
    school_platforms = Column(Text, nullable=True, comment="学校现有平台(逗号分隔)")
    school_digital_level = Column(String(20), nullable=True, comment="数字化支持程度")

    # === Step 4: Process Support Matrix (Q12) ===
    # JSON format: {"step_1": "A", "step_2": "B", ...}
    # A=专用系统, B=通用工具, C=手工/无, D=不适用
    process_support_matrix = Column(JSON, nullable=True, comment="13步流程支撑矩阵")

    # === Step 5: Pain Points & Status ===
    pain_points = Column(Text, nullable=True, comment="痛点(逗号分隔，最多3项)")
    work_status = Column(String(20), nullable=True, comment="工作状态评价")

    # === Step 6: Feature Needs ===
    ai_features_wanted = Column(Text, nullable=True, comment="期望的AI功能(逗号分隔，最多3项)")
    ai_experience = Column(String(20), nullable=True, comment="AI工具使用经验")
    suggestions = Column(Text, nullable=True, comment="建议与期望")

    # === Meta ===
    submitter_ip = Column(String(45), nullable=True, comment="提交IP")
    is_anonymous = Column(Integer, default=1)
