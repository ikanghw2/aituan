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
        print("  %s %s -> %d: %s" % (method, path, e.code, e.read().decode()[:200]))
        return None

r = api("POST", "/login", {"email": "admin@tuanwei.com", "password": "admin123"})
token = r["data"]["access_token"]

# Generate API key for content app
print("=== Generate API Key for content app ===")
r = api("POST", "/apps/4e9f5be9-3b8a-41be-8bb0-f6a4440125dc/api-keys", {}, token=token)
if r and r.get("data"):
    k = r["data"].get("token") or r["data"].get("api_key")
    print("  Content API Key:", k)
else:
    print("  Result:", r)

# Delete duplicate
print("\n=== Delete duplicate ===")
r = api("DELETE", "/apps/aff7616a-1c8a-4073-8f86-4613848e65e1", token=token)
if r:
    print("  Deleted duplicate app")

# Rename dataset
print("\n=== Rename dataset ===")
r = api("PATCH", "/datasets/227a61f4-38bd-4dd6-9854-c26fb2be43bb", {"name": "团建知识库"}, token=token)
print("  Rename result:", r)

# Final list
print("\n=== Final apps ===")
r = api("GET", "/apps?page=1&limit=50", token=token)
if r and r.get("data"):
    for app in r["data"]:
        print("  %s - %s" % (app["id"], app.get("name")))
        r2 = api("GET", "/apps/%s/api-keys" % app["id"], token=token)
        if r2 and r2.get("data") and isinstance(r2["data"], list) and len(r2["data"]) > 0:
            k = r2["data"][0].get("token") or r2["data"][0].get("api_key")
            print("    API Key:", k)

print("\n=== Datasets ===")
r = api("GET", "/datasets?page=1&limit=20", token=token)
if r and r.get("data"):
    for ds in r["data"]:
        print("  %s - %s (%d docs)" % (ds["id"], ds.get("name",""), ds.get("document_count",0)))
