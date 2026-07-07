import urllib.request, json

# Login first
data = json.dumps({'email': 'admin@tuanwei.com', 'password': 'admin123'}).encode()
req = urllib.request.Request('http://localhost:5001/console/api/login', data=data, headers={'Content-Type': 'application/json'})
r = urllib.request.urlopen(req)
token = json.loads(r.read())['data']['access_token']

# Get all model providers
req2 = urllib.request.Request(
    'http://localhost:5001/console/api/workspaces/current/model-providers',
    headers={'Authorization': 'Bearer ' + token}
)
r2 = urllib.request.urlopen(req2)
providers = json.loads(r2.read())
print("=== All providers ===")
print(json.dumps(providers, indent=2, ensure_ascii=False)[:2000])

# Get list of built-in provider entities
req3 = urllib.request.Request(
    'http://localhost:5001/console/api/workspaces/current/model-provider/provider-entities',
    headers={'Authorization': 'Bearer ' + token}
)
try:
    r3 = urllib.request.urlopen(req3)
    print("\n=== Provider entities ===")
    print(r3.read().decode()[:3000])
except urllib.error.HTTPError as e:
    print("\nProvider entities error:", e.code, e.read().decode()[:500])
