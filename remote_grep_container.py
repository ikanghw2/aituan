#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
HOST='124.221.109.214'; USER='ubuntu'; PASSWORD='e96khw$2'
cmds=[
 "docker exec ai-tuanwei-frontend sh -c 'ls -la /usr/share/nginx/html && grep -R \"张同学\\|大三团支书\\|用户画像 — 基于真实数据构建\\|康同学\" -n /usr/share/nginx/html 2>/dev/null | head -20'",
 "cd /home/ubuntu/ai-tuanwei && docker compose config --services",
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
