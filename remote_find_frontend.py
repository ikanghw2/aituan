#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko, sys
HOST='124.221.109.214'; USER='ubuntu'; PASSWORD='e96khw$2'
cmds=[
 'find /home/ubuntu/ai-tuanwei/frontend -maxdepth 4 -type f | sort | head -200',
 'grep -R "用户画像\|张同学\|survey" -n /home/ubuntu/ai-tuanwei/frontend/src /home/ubuntu/ai-tuanwei/frontend 2>/dev/null | head -100',
 'ls -la /home/ubuntu/ai-tuanwei/frontend && find /home/ubuntu/ai-tuanwei/frontend/src -maxdepth 3 -type d 2>/dev/null | sort',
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
