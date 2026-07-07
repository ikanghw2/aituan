"""
Dify API 客户端服务。
通过 Dify 的 Completion API 实现知识库增强问答，支持多种应用类型。
"""
import json
import requests
from typing import Optional
from app.core.config import settings


DIFY_BASE_URL = settings.DIFY_BASE_URL or "http://dify-api:5001"

# App type to API key mapping
_APP_KEYS = {
    "chat": settings.DIFY_API_KEY,
    "ppt": settings.DIFY_PPT_APP_KEY,
    "learning": settings.DIFY_LEARNING_APP_KEY,
}


def _get_app_key(app_type: str) -> str:
    key = _APP_KEYS.get(app_type, "") or settings.DIFY_API_KEY
    if not key:
        raise RuntimeError(f"DIFY_{app_type.upper()}_APP_KEY 未配置，请在 .env 中设置")
    return key


def chat_with_dify(
    query: str,
    user_id: str = "default",
    response_mode: str = "blocking",
    app_type: str = "chat",
    inputs: dict = None,
    timeout: int = 120,
) -> str:
    """
    调用 Dify Completion API 进行知识库增强问答。

    Args:
        query: 用户问题
        user_id: 用户标识
        response_mode: blocking（同步）或 streaming（流式）
        app_type: 应用类型（chat / ppt / learning）
        inputs: 额外输入参数
        timeout: 请求超时秒数（PPT 生成建议 300）

    Returns:
        AI 回答文本
    """
    api_key = _get_app_key(app_type)
    url = f"{DIFY_BASE_URL}/v1/completion-messages"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    merged_inputs = dict(inputs or {})
    # Dify 1.14.2 的 app 需要 query 在 inputs 中
    if "query" not in merged_inputs:
        merged_inputs["query"] = query
    payload = {
        "inputs": merged_inputs,
        "query": query,
        "response_mode": response_mode,
        "user": user_id,
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        return data.get("answer", "")
    except requests.exceptions.Timeout:
        raise RuntimeError("Dify API 请求超时，请检查网络连接")
    except requests.exceptions.ConnectionError:
        raise RuntimeError(f"无法连接到 Dify API ({DIFY_BASE_URL})，请确认 Dify 服务已启动")
    except Exception as e:
        raise RuntimeError(f"Dify API 调用失败: {str(e)}")


def chat_with_dify_stream(
    query: str,
    user_id: str = "default",
    app_type: str = "chat",
    inputs: dict = None,
) -> requests.Response:
    """
    流式调用 Dify API（用于 SSE 场景）。
    返回 Response 对象，外部逐行读取。

    Args:
        query: 用户问题
        user_id: 用户标识
        app_type: 应用类型（chat / ppt / learning）
        inputs: 额外输入参数

    Returns:
        requests.Response (流式)
    """
    api_key = _get_app_key(app_type)
    url = f"{DIFY_BASE_URL}/v1/completion-messages"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    merged_inputs = dict(inputs or {})
    if "query" not in merged_inputs:
        merged_inputs["query"] = query
    payload = {
        "inputs": merged_inputs,
        "query": query,
        "response_mode": "streaming",
        "user": user_id,
    }

    return requests.post(url, headers=headers, json=payload, stream=True, timeout=120)
