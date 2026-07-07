#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, paramiko
from pathlib import Path
HOST='124.221.109.214'
USER='ubuntu'
PASSWORD='e96khw$2'
LOCAL=Path(r'D:\大学学习\vscode\AI+团建\frontend\src\pages\survey-admin\index.tsx')
REMOTE='/home/ubuntu/ai-tuanwei/frontend/src/pages/survey-admin/index.tsx'
PROJECT='/home/ubuntu/ai-tuanwei'

client=paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, username=USER, password=PASSWORD, timeout=20, look_for_keys=False, allow_agent=False)

sftp=client.open_sftp()
# Ensure remote dir exists
try:
    sftp.stat('/home/ubuntu/ai-tuanwei/frontend/src/pages/survey-admin')
except FileNotFoundError:
    raise RuntimeError('remote survey-admin directory not found')
# Backup current remote file then upload
backup_cmd=f'cp {REMOTE} {REMOTE}.bak.$(date +%Y%m%d%H%M%S)'
stdin, stdout, stderr = client.exec_command(backup_cmd, timeout=30)
rc=stdout.channel.recv_exit_status()
if rc != 0:
    raise RuntimeError(stderr.read().decode('utf-8','replace'))
sftp.put(str(LOCAL), REMOTE)
sftp.close()
print('uploaded', LOCAL, '->', REMOTE)

cmds=[
    f'cd {PROJECT} && docker compose build frontend',
    f'cd {PROJECT} && docker compose up -d frontend',
    'docker ps --filter name=ai-tuanwei-frontend --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"',
]
for cmd in cmds:
    print(f'\n$ {cmd}')
    stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
    # stream output
    out_chunks=[]; err_chunks=[]
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            data=stdout.channel.recv(4096).decode('utf-8','replace')
            print(data, end='')
            out_chunks.append(data)
        if stderr.channel.recv_stderr_ready():
            data=stderr.channel.recv_stderr(4096).decode('utf-8','replace')
            print(data, end='', file=sys.stderr)
            err_chunks.append(data)
    while stdout.channel.recv_ready():
        data=stdout.channel.recv(4096).decode('utf-8','replace')
        print(data, end='')
    while stderr.channel.recv_stderr_ready():
        data=stderr.channel.recv_stderr(4096).decode('utf-8','replace')
        print(data, end='', file=sys.stderr)
    rc=stdout.channel.recv_exit_status()
    print(f'\n(exit {rc})')
    if rc != 0:
        client.close()
        raise SystemExit(rc)
client.close()
print('\ndeploy done')
