import requests
import json
from typing import Optional, List
from app.core.config import settings

ACCESS_TOKEN_CACHE = {"token": None, "expires_at": 0}


def _get_access_token() -> str:
    """获取企业微信 access_token，带缓存"""
    import time
    now = time.time()
    if ACCESS_TOKEN_CACHE["token"] and now < ACCESS_TOKEN_CACHE["expires_at"]:
        return ACCESS_TOKEN_CACHE["token"]

    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
    params = {
        "corpid": settings.WEWORK_CORP_ID,
        "corpsecret": settings.WEWORK_SECRET,
    }
    resp = requests.get(url, params=params, timeout=10)
    data = resp.json()
    if data.get("errcode") == 0:
        ACCESS_TOKEN_CACHE["token"] = data["access_token"]
        ACCESS_TOKEN_CACHE["expires_at"] = now + data.get("expires_in", 7200) - 200
        return data["access_token"]
    raise Exception(f"获取企业微信 token 失败: {data.get('errmsg')}")


def send_app_message(
    user_ids: List[str],
    title: str,
    content: str,
    url: str = "",
) -> dict:
    """发送企业微信应用消息（图文卡片）"""
    access_token = _get_access_token()
    api_url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"

    payload = {
        "touser": "|".join(user_ids),
        "msgtype": "textcard",
        "agentid": int(settings.WEWORK_AGENT_ID),
        "textcard": {
            "title": title,
            "description": content,
            "url": url or "https://work.weixin.qq.com",
            "btntxt": "查看详情",
        },
    }
    resp = requests.post(api_url, json=payload, timeout=10)
    return resp.json()


def send_text_message(user_ids: List[str], content: str) -> dict:
    """发送企业微信文本消息"""
    access_token = _get_access_token()
    api_url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"

    payload = {
        "touser": "|".join(user_ids),
        "msgtype": "text",
        "agentid": int(settings.WEWORK_AGENT_ID),
        "text": {"content": content},
    }
    resp = requests.post(api_url, json=payload, timeout=10)
    return resp.json()


def send_bot_webhook(webhook_url: str, content: str) -> dict:
    """发送群机器人消息"""
    payload = {
        "msgtype": "markdown",
        "markdown": {"content": content},
    }
    resp = requests.post(webhook_url, json=payload, timeout=10)
    return resp.json()


def get_oauth_url(redirect_uri: str, state: str = "state") -> str:
    """构造企业微信 OAuth2 授权链接"""
    base = "https://open.weixin.qq.com/connect/oauth2/authorize"
    params = (
        f"?appid={settings.WEWORK_CORP_ID}"
        f"&redirect_uri={redirect_uri}"
        f"&response_type=code"
        f"&scope=snsapi_base"
        f"&state={state}#wechat_redirect"
    )
    return base + params


def get_user_info_by_code(code: str) -> dict:
    """通过 OAuth code 获取用户信息"""
    access_token = _get_access_token()
    # 获取 userid
    url = f"https://qyapi.weixin.qq.com/cgi-bin/user/getuserinfo?access_token={access_token}&code={code}"
    resp = requests.get(url, timeout=10)
    data = resp.json()
    if data.get("errcode") != 0:
        raise Exception(f"OAuth 登录失败: {data.get('errmsg')}")
    return data
