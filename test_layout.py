import requests, json
r = requests.post("http://localhost:8000/api/v1/auth/login",
    json={"student_id": "admin", "password": "admin123"})
token = r.json()["data"]["access_token"]
r2 = requests.post("http://localhost:8000/api/v1/agent/generate-ppt",
    json={"theme": "科技创新大赛", "requirements": "大学生", "page_count": 10},
    headers={"Authorization": "Bearer " + token})
d = r2.json()
print(json.dumps(d, ensure_ascii=False)[:1000])
