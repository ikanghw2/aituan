import paramiko, os, glob, io

HOST = '124.221.109.214'
USER = 'ubuntu'
PASSWORD = 'e96khw$2'

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, username=USER, password=PASSWORD, timeout=15)
sftp = client.open_sftp()

# Write test script
code = '''
import requests, json, os, glob

BASE = "http://localhost:8000/api/v1"
r = requests.post(BASE + "/auth/login", json={"student_id":"2024001","password":"123456"}, timeout=10)
token = r.json()["data"]["access_token"]
headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}

outline = {"pages": [
    {"type": "cover", "title": "Test Cover", "content": "", "points": []},
    {"type": "content", "title": "Test Content", "content": "", "points": ["point 1", "point 2"]},
    {"type": "end", "title": "Thanks", "content": "", "points": []}
]}

r2 = requests.post(BASE + "/agent/generate-ppt", json={"theme":"ceshi","page_count":3,"outline":outline}, headers=headers, timeout=300)
data = r2.json()
print("Message:", data.get("message",""))
fp = data.get("data",{}).get("file_path","")
print("File:", fp)

svg_dirs = sorted(glob.glob("uploads/ppt/svg_*"), key=os.path.getmtime, reverse=True)
if svg_dirs:
    svg_dir = svg_dirs[0]
    print("SVG dir:", svg_dir)
    for f in sorted(os.listdir(svg_dir)):
        if f.endswith(".svg"):
            path = os.path.join(svg_dir, f)
            content = open(path).read()
            print("FILE:", f, "LEN:", len(content))
            print(content[:800])
            print("...")
            has_use = "<use data-icon" in content
            has_g = "<g transform" in content
            has_path = "<path d=" in content
            has_rect = "<rect" in content
            has_colors = "fill=" in content
            print("  use-data-icon:", has_use, "g-transform:", has_g, "path:", has_path)
            print("  rect:", has_rect, "colors:", has_colors)
            print("---")
else:
    print("No SVG directories found!")
'''

sftp.putfo(io.BytesIO(code.encode()), '/home/ubuntu/ai-tuanwei/backend/app/test_svg_q.py')
sftp.close()

stdin, stdout, stderr = client.exec_command('docker exec ai-tuanwei-backend python3 /app/app/test_svg_q.py 2>&1', timeout=310)
out = stdout.read().decode().strip()
print(out[:8000])
err = stderr.read().decode().strip()
if err and 'bashrc' not in err: print('ERR:', err[:300])
client.exec_command('rm /home/ubuntu/ai-tuanwei/backend/app/test_svg_q.py', timeout=5)
client.close()