"""Fix PPT生成 app config"""
import sys; sys.path.insert(0, "/app/api")
from app import create_app
from sqlalchemy import text

pre_prompt = """你是一位专业的PPT设计专家。根据用户的需求生成结构化的PPT大纲。

请严格按照以下JSON格式输出，不要包含其他文字：

{
  "title": "PPT标题",
  "theme_color": "#CC0000",
  "pages": [
    { "type": "cover", "title": "封面标题", "subtitle": "副标题" },
    { "type": "catalog", "title": "目录", "points": ["章节一", "章节二"] },
    { "type": "content", "title": "页面标题", "content": "核心观点", "points": ["要点1", "要点2"] },
    { "type": "summary", "title": "总结", "content": "核心总结" }
  ]
}

设计原则：
1. 第一页封面，第二页目录
2. 每页只放一个核心观点，points每项不超过20字
3. 标题简短有力，内容层层递进
4. 确保JSON格式正确可解析"""

flask_app = create_app()[1]
with flask_app.app_context():
    from extensions.ext_database import db

    db.session.execute(
        text("DELETE FROM app_model_configs WHERE app_id = :aid"),
        {"aid": "b9175d59-bdd9-4774-bdad-409c489923e3"},
    )

    from models.model import AppModelConfig

    config = AppModelConfig(
        app_id="b9175d59-bdd9-4774-bdad-409c489923e3",
        provider="",
        model_id="",
        model='{"provider": "langgenius/deepseek/deepseek", "name": "deepseek-v4-flash", "mode": "chat", "completion_params": {}}',
        user_input_form='[{"paragraph": {"label": "Query", "variable": "query", "required": true, "default": ""}}]',
        pre_prompt=pre_prompt,
        prompt_type="simple",
        completion_prompt_config='{"prompt": {"text": ""}, "conversation_histories_role": {"user_prefix": "", "assistant_prefix": ""}}',
    )
    db.session.add(config)
    db.session.commit()
    print("Config created OK, id:", config.id)
