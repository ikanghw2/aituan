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

# Try with model as object (model_config wrapper needed)
print("Try with model object:")
r = api("POST", "/apps/ed7ba414-105e-4037-8633-0161cca5892d/model-config", {
    "model_config": {
        "provider": "langgenius/openai/openai",
        "model": {
            "name": "deepseek-chat"
        },
        "mode": "chat",
        "completion_params": {
            "temperature": 0.7,
            "max_token": 4096,
            "top_p": 0.9
        }
    }
}, token=token)
if r:
    print(json.dumps(r, indent=2)[:300])
else:
    # Try with credentials
    print("Try with credentials:")
    r = api("POST", "/apps/ed7ba414-105e-4037-8633-0161cca5892d/model-config", {
        "model_config": {
            "provider": "langgenius/openai/openai",
            "model": "deepseek-chat",
            "credentials": {
                "openai_api_key": "sk-REDACTED",
                "openai_api_base": "https://api.deepseek.com/v1"
            },
            "mode": "chat"
        }
    }, token=token)
    if r:
        print(json.dumps(r, indent=2)[:300])
