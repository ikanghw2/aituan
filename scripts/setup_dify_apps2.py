"""
Dify Auto Setup - find apps, get API keys, create content app
"""
import urllib.request, urllib.error, json, sys

DIFY_URL = "http://dify-api:5001"

def api(method, path, data=None, token=None):
    url = f"{DIFY_URL}/console/api{path}"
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
        print(f"  {method} {path} -> {e.code}: {err[:200]}")
        return None

# Login
r = api("POST", "/login", {"email": "admin@tuanwei.com", "password": "admin123"})
token = r["data"]["access_token"]
print("=== LOGIN OK ===")

# List all apps
r = api("GET", "/apps?page=1&limit=50", token=token)
chat_id = None
content_id = None
if r and r.get("data"):
    for app in r["data"]:
        print(f"  App: {app['id']} - '{app['name']}' ({app['mode']})")
        if "团务问答" in app["name"] or "chat" in app["name"].lower() or "问答" in app["name"]:
            chat_id = app["id"]

# Create content app
print("\n=== Creating content app ===")
r = api("POST", "/apps", {
    "name": "TuanweiContentGen",
    "mode": "completion",
    "description": "AI+团建 PPT和每日一学内容生成"
}, token=token)
if r and r.get("data"):
    content_id = r["data"]["id"]
    print(f"  Created: {content_id}")
else:
    # Maybe it already exists with different name
    r = api("GET", "/apps?page=1&limit=50", token=token)
    if r and r.get("data"):
        for app in r["data"]:
            if "Content" in app["name"] or "内容" in app["name"]:
                content_id = app["id"]
                print(f"  Found existing content app: {content_id}")

# Get API keys for both apps
print("\n=== Getting API Keys ===")
chat_key = None
content_key = None

if chat_id:
    r = api("GET", f"/apps/{chat_id}/api-keys", token=token)
    if r and r.get("data"):
        keys = r["data"]
        if isinstance(keys, list) and len(keys) > 0:
            chat_key = keys[0].get("token") or keys[0].get("api_key")
    if not chat_key:
        r = api("GET", f"/apps/{chat_id}/api-key", token=token)
        if r:
            chat_key = r.get("api_key") or r.get("token")
    if chat_key:
        print(f"  Chat App API Key: {chat_key}")

if content_id:
    r = api("GET", f"/apps/{content_id}/api-keys", token=token)
    if r and r.get("data"):
        keys = r["data"]
        if isinstance(keys, list) and len(keys) > 0:
            content_key = keys[0].get("token") or keys[0].get("api_key")
    if not content_key:
        r = api("GET", f"/apps/{content_id}/api-key", token=token)
        if r:
            content_key = r.get("api_key") or r.get("token")
    if content_key:
        print(f"  Content App API Key: {content_key}")

# List datasets
print("\n=== Datasets ===")
r = api("GET", "/datasets?page=1&limit=20", token=token)
if r and r.get("data"):
    for ds in r["data"]:
        print(f"  Dataset: {ds['id']} - '{ds.get('name', '')}' ({ds.get('document_count', 0)} docs)")

# Summary
print("\n=== SUMMARY ===")
print(f"Chat App ID: {chat_id}")
print(f"Content App ID: {content_id}")
if chat_key:
    print(f"\nDIFY_API_KEY={chat_key}")
if content_key:
    print(f"DIFY_PPT_APP_KEY={content_key}")
    print(f"DIFY_LEARNING_APP_KEY={content_key}")
