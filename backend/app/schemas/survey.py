from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime


class SurveySubmit(BaseModel):
    """问卷提交"""
    grade_level: Optional[str] = None
    major_category: Optional[str] = None
    tenure: Optional[str] = None

    weekly_doc_hours: Optional[str] = None
    weekly_notification_hours: Optional[str] = None
    weekly_data_hours: Optional[str] = None
    weekly_activity_hours: Optional[str] = None
    weekly_ppt_hours: Optional[str] = None
    weekly_total_hours: Optional[str] = None

    school_platforms: Optional[List[str]] = None
    school_digital_level: Optional[str] = None

    process_support_matrix: Optional[Dict[str, str]] = None

    pain_points: Optional[List[str]] = None
    work_status: Optional[str] = None

    ai_features_wanted: Optional[List[str]] = None
    ai_experience: Optional[str] = None
    suggestions: Optional[str] = None


class SurveyResponseOut(BaseModel):
    id: int
    grade_level: Optional[str] = None
    major_category: Optional[str] = None
    tenure: Optional[str] = None
    weekly_doc_hours: Optional[str] = None
    weekly_notification_hours: Optional[str] = None
    weekly_data_hours: Optional[str] = None
    weekly_activity_hours: Optional[str] = None
    weekly_ppt_hours: Optional[str] = None
    weekly_total_hours: Optional[str] = None
    school_platforms: Optional[str] = None
    school_digital_level: Optional[str] = None
    process_support_matrix: Optional[dict] = None
    pain_points: Optional[str] = None
    work_status: Optional[str] = None
    ai_features_wanted: Optional[str] = None
    ai_experience: Optional[str] = None
    suggestions: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class SurveyStats(BaseModel):
    total_responses: int
    grade_distribution: dict = {}
    major_distribution: dict = {}
    tenure_distribution: dict = {}
    avg_weekly_hours: dict = {}
    platform_distribution: dict = {}
    school_digital_distribution: dict = {}
    pain_point_distribution: dict = {}
    work_status_distribution: dict = {}
    feature_distribution: dict = {}
    ai_experience_distribution: dict = {}
    process_support_summary: dict = {}  # {"step_1": {"A": 5, "B": 10, ...}, ...}


class SurveyReport(BaseModel):
    stats: SurveyStats
    ai_analysis: Optional[str] = None