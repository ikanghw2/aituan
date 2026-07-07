#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import paramiko, sys
HOST='124.221.109.214'
USER='ubuntu'
PASSWORD='e96khw$2'
cmds=[
    'pwd',
    'ls -la ~',
    'docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}" 2>/dev/null || true',
    'ls -la ~/AI+团建 ~/AI团务管理平台 ~/ai-tuanwei ~/AI 2>/dev/null || true',
    'find ~ -maxdepth 3 -name docker-compose.yml -o -name compose.yaml 2>/dev/null | head -20',
]
client=paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, username=USER, password=PASSWORD, timeout=20, look_for_keys=False, allow_agent=False)
for cmd in cmds:
    print(f'\n$ {cmd}')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=30)
    out=stdout.read().decode('utf-8','replace')
    err=stderr.read().decode('utf-8','replace')
    print(out, end='')
    if err:
        print(err, file=sys.stderr, end='')
client.close()
