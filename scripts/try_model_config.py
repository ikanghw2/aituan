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

# Try flat format (no nested model_config)
print("Try flat format:")
r = api("POST", "/apps/ed7ba414-105e-4037-8633-0161cca5892d/model-config", {
    "provider": "langgenius/openai/openai",
    "model": "deepseek-chat",
    "mode": "chat"
}, token=token)
if r:
    print(json.dumps(r, indent=2)[:300])
else:
    # Try get endpoint
    print("Try GET model-config:")
    r = api("GET", "/apps/ed7ba414-105e-4037-8633-0161cca5892d/model-config", token=token)
    if r:
        print(json.dumps(r, indent=2)[:500])
