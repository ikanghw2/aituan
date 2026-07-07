from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from app.core.database import get_db
from app.models.survey import SurveyResponse
from app.schemas.survey import SurveySubmit, SurveyResponseOut, SurveyStats, SurveyReport
from app.schemas.common import ApiResponse, PaginatedResponse
from app.api.v1.auth import get_current_user
import json

router = APIRouter(prefix="/survey", tags=["调研问卷"])


@router.post("/submit", response_model=ApiResponse)
def submit_survey(data: SurveySubmit, request: Request, db: Session = Depends(get_db)):
    """公开提交问卷（无需登录）"""
    survey = SurveyResponse(
        grade_level=data.grade_level,
        major_category=data.major_category,
        tenure=data.tenure,
        weekly_doc_hours=data.weekly_doc_hours,
        weekly_notification_hours=data.weekly_notification_hours,
        weekly_data_hours=data.weekly_data_hours,
        weekly_activity_hours=data.weekly_activity_hours,
        weekly_ppt_hours=data.weekly_ppt_hours,
        weekly_total_hours=data.weekly_total_hours,
        school_platforms=",".join(data.school_platforms) if data.school_platforms else None,
        school_digital_level=data.school_digital_level,
        process_support_matrix=data.process_support_matrix,
        pain_points=",".join(data.pain_points) if data.pain_points else None,
        work_status=data.work_status,
        ai_features_wanted=",".join(data.ai_features_wanted) if data.ai_features_wanted else None,
        ai_experience=data.ai_experience,
        suggestions=data.suggestions,
        submitter_ip=request.client.host if request.client else None,
    )
    db.add(survey)
    db.commit()
    return ApiResponse(code=200, message="提交成功", data={"id": survey.id})


@router.get("/stats", response_model=ApiResponse[SurveyStats])
def get_survey_stats(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """获取问卷统计（需登录）"""
    total = db.query(SurveyResponse).count()

    def count_distribution(column):
        rows = db.query(column, func.count(column)).filter(
            column.isnot(None), column != ""
        ).group_by(column).all()
        return {k: v for k, v in rows}

    grade_dist = count_distribution(SurveyResponse.grade_level)
    major_dist = count_distribution(SurveyResponse.major_category)
    tenure_dist = count_distribution(SurveyResponse.tenure)
    status_dist = count_distribution(SurveyResponse.work_status)
    ai_exp_dist = count_distribution(SurveyResponse.ai_experience)

    # Weekly hours distribution
    hour_fields = {
        "weekly_doc_hours": "文书撰写",
        "weekly_notification_hours": "通知传达",
        "weekly_data_hours": "数据管理",
        "weekly_activity_hours": "活动组织",
        "weekly_ppt_hours": "PPT制作",
        "weekly_total_hours": "总计",
    }
    avg_hours = {}
    for field, label in hour_fields.items():
        col = getattr(SurveyResponse, field)
        rows = db.query(col, func.count(col)).filter(
            col.isnot(None), col != ""
        ).group_by(col).all()
        avg_hours[label] = {k: v for k, v in rows}

    # Pain point distribution (comma-separated)
    pain_point_dist = {}
    all_pain_rows = db.query(SurveyResponse.pain_points).filter(
        SurveyResponse.pain_points.isnot(None), SurveyResponse.pain_points != ""
    ).all()
    for (row,) in all_pain_rows:
        for p in row.split(","):
            p = p.strip()
            if p:
                pain_point_dist[p] = pain_point_dist.get(p, 0) + 1

    # Tool/platform distribution
    platform_dist = {}
    all_platform_rows = db.query(SurveyResponse.school_platforms).filter(
        SurveyResponse.school_platforms.isnot(None), SurveyResponse.school_platforms != ""
    ).all()
    for (row,) in all_platform_rows:
        for p in row.split(","):
            p = p.strip()
            if p:
                platform_dist[p] = platform_dist.get(p, 0) + 1

    # Feature distribution
    feature_dist = {}
    all_feature_rows = db.query(SurveyResponse.ai_features_wanted).filter(
        SurveyResponse.ai_features_wanted.isnot(None), SurveyResponse.ai_features_wanted != ""
    ).all()
    for (row,) in all_feature_rows:
        for f in row.split(","):
            f = f.strip()
            if f:
                feature_dist[f] = feature_dist.get(f, 0) + 1

    # School digital level distribution
    digital_dist = count_distribution(SurveyResponse.school_digital_level)

    # Process support matrix summary
    matrix_summary = {}
    all_matrix_rows = db.query(SurveyResponse.process_support_matrix).filter(
        SurveyResponse.process_support_matrix.isnot(None), SurveyResponse.process_support_matrix != ""
    ).all()
    for (row,) in all_matrix_rows:
        try:
            matrix = json.loads(row) if isinstance(row, str) else row
            if isinstance(matrix, dict):
                for step_key, value in matrix.items():
                    if step_key not in matrix_summary:
                        matrix_summary[step_key] = {}
                    matrix_summary[step_key][value] = matrix_summary[step_key].get(value, 0) + 1
        except (json.JSONDecodeError, TypeError):
            pass

    stats = SurveyStats(
        total_responses=total,
        grade_distribution=grade_dist,
        major_distribution=major_dist,
        tenure_distribution=tenure_dist,
        avg_weekly_hours=avg_hours,
        platform_distribution=platform_dist,
        school_digital_distribution=digital_dist,
        pain_point_distribution=pain_point_dist,
        work_status_distribution=status_dist,
        feature_distribution=feature_dist,
        ai_experience_distribution=ai_exp_dist,
        process_support_summary=matrix_summary,
    )
    return ApiResponse(code=200, message="success", data=stats)


@router.get("/report", response_model=ApiResponse[SurveyReport])
def get_survey_report(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """获取问卷分析报告（含 AI 分析）"""
    stats_resp = get_survey_stats(db, _)
    stats = stats_resp.data

    # Generate AI analysis
    ai_analysis = None
    if stats.total_responses > 0:
        try:
            from app.services.ai_service import generate_survey_analysis
            stats_json = json.dumps(stats.dict(), ensure_ascii=False, indent=2)
            ai_analysis = generate_survey_analysis(stats_json)
        except Exception as e:
            ai_analysis = f"（AI 分析暂不可用：{str(e)}）"

    report = SurveyReport(stats=stats, ai_analysis=ai_analysis)
    return ApiResponse(code=200, message="success", data=report)


@router.get("/list", response_model=ApiResponse[PaginatedResponse[SurveyResponseOut]])
def list_surveys(page: int = 1, page_size: int = 20, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """问卷列表（需登录）"""
    query = db.query(SurveyResponse).order_by(SurveyResponse.created_at.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return ApiResponse(
        code=200, message="success",
        data=PaginatedResponse(
            items=[SurveyResponseOut.from_orm(item) for item in items],
            total=total, page=page, page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
        ),
    )


@router.delete("/{survey_id}", response_model=ApiResponse)
def delete_survey(survey_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """删除问卷（需登录）"""
    survey = db.query(SurveyResponse).filter(SurveyResponse.id == survey_id).first()
    if not survey:
        raise HTTPException(status_code=404, detail="问卷不存在")
    db.delete(survey)
    db.commit()
    return ApiResponse(code=200, message="删除成功")
