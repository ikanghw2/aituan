"""
Dify Knowledge Sync Service
通过 Dify Console API 同步知识库文档到 Dify Dataset
"""
import json
import urllib.request
import urllib.error
import http.cookiejar
import time
from typing import Optional
from app.core.config import settings


DIFY_CONSOLE_URL = settings.DIFY_BASE_URL or "http://dify-api:5001"

# Cookie jar maintain session across calls
_cookie_jar = http.cookiejar.CookieJar()
_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cookie_jar))
_csrf_token: str | None = None


def _get_admin_token() -> str:
    """登录 Dify Console 获取 admin token"""
    global _csrf_token
    url = f"{DIFY_CONSOLE_URL}/console/api/login"
    data = json.dumps({
        "email": settings.DIFY_ADMIN_EMAIL,
        "password": settings.DIFY_ADMIN_PASSWORD,
    }).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    _opener.open(req, timeout=30)
    access_token = None
    for cookie in _cookie_jar:
        if cookie.name == "access_token":
            access_token = cookie.value
        if cookie.name == "csrf_token":
            _csrf_token = cookie.value
    if not access_token:
        raise RuntimeError("无法获取 Dify access_token，请检查 Dify 登录配置")
    return access_token


def _api_call(method: str, path: str, data: dict = None, files: dict = None, token: str = None) -> dict:
    """通用的 Dify Console API 调用"""
    if not token:
        token = _get_admin_token()
    url = f"{DIFY_CONSOLE_URL}/console/api{path}"
    headers = {
        "Authorization": f"Bearer {token}",
    }
    # CSRF token needed for state-changing methods
    if method in ("POST", "PUT", "PATCH", "DELETE") and _csrf_token:
        headers["X-CSRF-TOKEN"] = _csrf_token

    if files:
        # Multipart upload
        import uuid
        boundary = f"----{uuid.uuid4().hex}"
        body = b""
        for field_name, (filename, filedata, content_type) in files.items():
            body += f"--{boundary}\r\n".encode()
            body += f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode()
            body += f"Content-Type: {content_type}\r\n\r\n".encode()
            body += filedata + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
    else:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode() if data else None
        req = urllib.request.Request(url, data=body, headers=headers, method=method)

    try:
        resp = _opener.open(req, timeout=30)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err_body = e.read().decode()
        raise RuntimeError(f"Dify API error ({e.code}): {err_body[:300]}")


def _ensure_dataset(token: str) -> str:
    """确保 Dataset 存在，返回 dataset_id"""
    result = _api_call("GET", "/datasets?page=1&limit=20", token=token)
    datasets = result.get("data", [])
    for ds in datasets:
        if ds.get("name") == "团建知识库":
            return ds["id"]
    result = _api_call("POST", "/datasets", {
        "name": "团建知识库",
        "description": "AI+团建平台同步的知识库文档",
        "indexing_technique": "high_quality",
        "permission": "only_me",
    }, token=token)
    return result["data"]["id"]


def _wait_for_indexing(dataset_id: str, batch_id: str, token: str, timeout: int = 120):
    """等待文档索引完成"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        result = _api_call("GET", f"/datasets/{dataset_id}/documents?page=1&limit=20", token=token)
        docs = result.get("data", [])
        for doc in docs:
            if doc.get("batch") == batch_id:
                status = doc.get("indexing_status", "")
                if status == "completed":
                    return True
                if status == "error":
                    return False
        time.sleep(3)
    return False


def sync_upload_document(title: str, text_content: str, file_path: str = None) -> dict:
    """上传文档到 Dify Dataset"""
    token = _get_admin_token()
    dataset_id = _ensure_dataset(token)

    try:
        if file_path:
            with open(file_path, "rb") as f:
                file_data = f.read()
            import os
            filename = os.path.basename(file_path)
            result = _api_call("POST", f"/datasets/{dataset_id}/document/create-by-file", files={
                "file": (filename, file_data, "application/octet-stream"),
            }, data={"process_rule": json.dumps({"mode": "automatic"})}, token=token)
        else:
            result = _api_call("POST", f"/datasets/{dataset_id}/document/create-by-text", data={
                "name": title,
                "text": text_content,
                "process_rule": {"mode": "automatic"},
            }, token=token)

        return {"dataset_id": dataset_id, "result": result}
    except Exception as e:
        return {"dataset_id": dataset_id, "error": str(e)}


def sync_delete_document(dify_doc_id: str) -> bool:
    """从 Dify Dataset 删除文档"""
    token = _get_admin_token()
    try:
        _api_call("DELETE", f"/datasets/documents/{dify_doc_id}", token=token)
        return True
    except:
        return False
