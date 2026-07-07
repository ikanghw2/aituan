#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')
HOST='124.221.109.214'; USER='ubuntu'; PASSWORD='e96khw$2'
cmds=[
 "docker ps --filter name=ai-tuanwei-frontend --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}'",
 "docker exec ai-tuanwei-frontend sh -c 'ls -la /usr/share/nginx/html/assets'",
 "docker exec ai-tuanwei-frontend sh -c 'grep -R \"康同学\" -n /usr/share/nginx/html 2>/dev/null | head -5; true'",
 "docker exec ai-tuanwei-frontend sh -c 'grep -R \"张同学\" -n /usr/share/nginx/html 2>/dev/null | head -5; true'",
 "docker exec ai-tuanwei-frontend sh -c 'grep -R \"大三团支书\" -n /usr/share/nginx/html 2>/dev/null | head -5; true'",
 "python3 - <<'PY'\nimport urllib.request\nhtml=urllib.request.urlopen('http://127.0.0.1', timeout=10).read().decode('utf-8','replace')\nprint(html[:500])\nprint('BTiZqoYh' in html, 'CLI2DdJl' in html)\nPY",
]
client=paramiko.SSHClient(); client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, username=USER, password=PASSWORD, timeout=20, look_for_keys=False, allow_agent=False)
for cmd in cmds:
 print('\n$ '+cmd)
 stdin, stdout, stderr=client.exec_command(cmd, timeout=60)
 print(stdout.read().decode('utf-8','replace'), end='')
 err=stderr.read().decode('utf-8','replace')
 if err: print(err, file=sys.stderr, end='')
client.close()
