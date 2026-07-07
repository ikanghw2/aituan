import urllib.request, json

def api(method, path, data=None, token=None):
    url = "http://dify-api:5001/console/api" + path
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("  %s %s -> %d: %s" % (method, path, e.code, e.read().decode()[:500]))
        return None

r = api("POST", "/login", {"email": "admin@tuanwei.com", "password": "admin123"})
token = r["data"]["access_token"]
print("Token OK")

# Correct format: model is an object with provider and name
model_config = {
    "model": {
        "provider": "langgenius/openai/openai",
        "name": "deepseek-chat",
        "mode": "chat",
        "completion_params": {
            "temperature": 0.7,
            "max_token": 4096,
            "top_p": 0.9
        }
    }
}

print("\n=== Set model for chat app ===")
r = api("POST", "/apps/ed7ba414-105e-4037-8633-0161cca5892d/model-config", model_config, token=token)
if r:
    print("  Chat app OK:", json.dumps(r, indent=2)[:200])

print("\n=== Set model for content app ===")
r = api("POST", "/apps/4e9f5be9-3b8a-41be-8bb0-f6a4440125dc/model-config", model_config, token=token)
if r:
    print("  Content app OK:", json.dumps(r, indent=2)[:200])

# Test chat API
print("\n=== Test chat API ===")
req = urllib.request.Request("http://dify-api:5001/v1/completion-messages",
    data=json.dumps({"inputs": {}, "query": "你好", "response_mode": "blocking", "user": "test"}).encode(),
    headers={"Authorization": "Bearer app-lMOsCnPEEGxTixOe9LyQZ65w", "Content-Type": "application/json"})
try:
    resp = urllib.request.urlopen(req, timeout=60)
    result = json.loads(resp.read())
    print("  Answer:", result.get("answer", "")[:200])
except urllib.error.HTTPError as e:
    print("  Error:", e.code, e.read().decode()[:300])
