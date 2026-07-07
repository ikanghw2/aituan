from app.core.config import settings
from app.services.wework import send_text_message
from typing import List, Optional
from datetime import datetime


def push_learning_to_wework(
    user_wework_ids: List[str],
    title: str,
    content: str,
    summary: str = "",
) -> dict:
    """推送每日一学到企业微信"""
    message = f"""【团员每日一学】{title}

{summary if summary else content[:200]}

---
请点击查看详情并完成学习打卡"""

    try:
        result = send_text_message(user_wework_ids, message)
        return result
    except Exception as e:
        raise Exception(f"企业微信推送失败: {str(e)}")


def format_learning_for_wework(title: str, content: str, summary: str = "") -> str:
    """格式化学习内容为企业微信消息"""
    formatted = f"""📖 **团员每日一学**

**{title}**

{summary}

{content[:500]}

---
💡 请认真学习以上内容，培养每日学习的良好习惯！
"""
    return formatted
