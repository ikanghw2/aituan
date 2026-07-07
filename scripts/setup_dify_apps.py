"""
Dify 自动配置脚本
- 创建/查找应用
- 配置模型为 DeepSeek Chat
- 发布应用获取 API Key
- 绑定知识库到聊天应用
"""
import urllib.request
import urllib.error
import json
import re
import sys


DIFY_CONSOLE_URL = "http://dify-api:5001"
ADMIN_EMAIL = "admin@tuanwei.com"
ADMIN_PASSWORD = "admin123"


def api_call(method, path, data=None, token=None):
    url = f"{DIFY_CONSOLE_URL}/console/api{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err = e.read().decode()
        print(f"  [WARN] {method} {path} -> {e.code}: {err[:200]}")
        return None


def login():
    result = api_call("POST", "/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    if result:
        print(f"  Login OK, token: {result['data']['access_token'][:20]}...")
        return result["data"]["access_token"]
    print("  Login FAILED!")
    return None


def find_or_create_app(token, name, mode="completion"):
    """查找或创建应用"""
    # List existing apps
    result = api_call("GET", "/apps?page=1&limit=50", token=token)
    if result and result.get("data"):
        for app in result["data"]:
            if app.get("name") == name:
                print(f"  Found existing app '{name}', id={app['id']}")
                return app["id"]

    # Create new app
    print(f"  Creating app '{name}'...")
    result = api_call("POST", "/apps", {
        "name": name,
        "mode": mode,
        "description": f"AI+团建平台 {name}",
    }, token=token)
    if result and result.get("data"):
        app_id = result["data"]["id"]
        print(f"  Created app '{name}', id={app_id}")
        return app_id

    print(f"  Failed to create app '{name}'!")
    return None


def get_model_provider_config(token):
    """获取 OpenAI provider 配置，用于设置模型"""
    result = api_call("GET", "/workspaces/current/model-providers", token=token)
    if result and result.get("data"):
        for p in result["data"]:
            if "openai" in p.get("provider", ""):
                return p
    return None


def configure_app_model(token, app_id, model="deepseek-chat"):
    """配置应用的模型"""
    # Get current model config
    result = api_call("GET", f"/apps/{app_id}/model-config", token=token)
    if result is None:
        # Try alternate endpoint
        result = api_call("GET", f"/apps/{app_id}", token=token)

    model_config = {
        "provider": "langgenius/openai/openai",
        "model": model,
        "mode": "chat",
        "completion_params": {
            "temperature": 0.7,
            "max_token": 4096,
            "top_p": 0.9,
        },
    }

    result = api_call("POST", f"/apps/{app_id}/model-config", {
        "model_config": model_config,
    }, token=token)
    if result:
        print(f"  Model configured: {model}")
        return True
    print(f"  Model config may need manual setup")
    return False


def publish_and_get_api_key(token, app_id):
    """发布应用并获取 API Key"""
    # Publish
    result = api_call("POST", f"/apps/{app_id}/publish", token=token)
    if result:
        print(f"  App published")
    else:
        print(f"  Publish may have failed, continuing...")

    # Get API key
    result = api_call("GET", f"/apps/{app_id}/api-keys", token=token)
    if result and result.get("data"):
        keys = result["data"]
        if isinstance(keys, list) and len(keys) > 0:
            api_key = keys[0].get("token") or keys[0].get("api_key")
            if api_key:
                print(f"  API Key: {api_key[:20]}...")
                return api_key

    # Try alternate endpoint
    result = api_call("GET", f"/apps/{app_id}/api-key", token=token)
    if result and result.get("api_key"):
        print(f"  API Key: {result['api_key'][:20]}...")
        return result["api_key"]

    print(f"  Could not get API Key!")
    return None


def bind_dataset_to_app(token, app_id, dataset_id):
    """绑定知识库到应用"""
    result = api_call("POST", f"/apps/{app_id}/datasets", {
        "datasets": [dataset_id],
    }, token=token)
    if result:
        print(f"  Dataset {dataset_id} bound to app {app_id}")
        return True
    print(f"  Could not bind dataset")
    return False


def main():
    print("=== Dify Auto Setup ===")

    token = login()
    if not token:
        print("Login failed, aborting")
        sys.exit(1)

    # Step 1: Find or create apps
    print("\n--- Step 1: Apps ---")
    chat_app_id = find_or_create_app(token, "团务问答助手", "completion")
    content_app_id = find_or_create_app(token, "团务内容生成", "completion")

    if not chat_app_id:
        print("Chat app not available, aborting")
        sys.exit(1)

    # Step 2: Configure models
    print("\n--- Step 2: Model Config ---")
    provider = get_model_provider_config(token)
    if provider:
        print(f"  Provider: {provider.get('provider')}, status: {provider.get('custom_configuration', {}).get('status')}")
    else:
        print("  No OpenAI provider found - may need manual model config")

    if chat_app_id:
        configure_app_model(token, chat_app_id, "deepseek-chat")
    if content_app_id:
        configure_app_model(token, content_app_id, "deepseek-chat")

    # Step 3: Publish and get API keys
    print("\n--- Step 3: API Keys ---")
    chat_key = publish_and_get_api_key(token, chat_app_id) if chat_app_id else None
    content_key = publish_and_get_api_key(token, content_app_id) if content_app_id else None

    # Step 4: Find dataset and bind to chat app
    print("\n--- Step 4: Dataset Binding ---")
    result = api_call("GET", "/datasets?page=1&limit=20", token=token)
    dataset_id = None
    if result and result.get("data"):
        for ds in result["data"]:
            if ds.get("name") == "团建知识库":
                dataset_id = ds["id"]
                print(f"  Found dataset '{ds['name']}', id={dataset_id}")
                break
        if not dataset_id and result["data"]:
            dataset_id = result["data"][0]["id"]
            print(f"  Using first dataset, id={dataset_id}")

    if dataset_id and chat_app_id:
        bind_dataset_to_app(token, chat_app_id, dataset_id)

    # Summary
    print("\n=== Summary ===")
    print(f"Chat App ID: {chat_app_id}")
    print(f"Content App ID: {content_app_id}")
    if chat_key:
        print(f"DIFY_API_KEY={chat_key}")
    if content_key:
        print(f"DIFY_PPT_APP_KEY={content_key}")
        print(f"DIFY_LEARNING_APP_KEY={content_key}")
    print("\nUpdate your .env with these values.")


if __name__ == "__main__":
    main()
