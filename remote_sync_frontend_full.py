#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, tarfile, tempfile, paramiko
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
HOST='124.221.109.214'; USER='ubuntu'; PASSWORD='e96khw$2'
BASE=Path(r'D:\大学学习\vscode\AI+团建')
LOCAL_FRONTEND=BASE/'frontend'
REMOTE_PROJECT='/home/ubuntu/ai-tuanwei'
REMOTE_TAR='/home/ubuntu/frontend-sync.tar.gz'

exclude_dirs={'node_modules','dist','.vite'}
exclude_files={'tsconfig.tsbuildinfo'}

def make_tar(path):
    tmp=Path(tempfile.gettempdir())/'frontend-sync.tar.gz'
    if tmp.exists(): tmp.unlink()
    with tarfile.open(tmp, 'w:gz') as tar:
        for p in path.rglob('*'):
            rel=p.relative_to(path)
            if any(part in exclude_dirs for part in rel.parts):
                continue
            if p.name in exclude_files:
                continue
            tar.add(p, arcname=str(Path('frontend')/rel))
    return tmp

tar_path=make_tar(LOCAL_FRONTEND)
print('created tar', tar_path, tar_path.stat().st_size)

client=paramiko.SSHClient(); client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, username=USER, password=PASSWORD, timeout=20, look_for_keys=False, allow_agent=False)
sftp=client.open_sftp()
sftp.put(str(tar_path), REMOTE_TAR)
sftp.close()
print('uploaded tar to', REMOTE_TAR)

cmds=[
    f'cd {REMOTE_PROJECT} && cp -a frontend frontend.bak.$(date +%Y%m%d%H%M%S)',
    f'cd {REMOTE_PROJECT} && rm -rf frontend && tar -xzf {REMOTE_TAR}',
    f'cd {REMOTE_PROJECT} && grep -R "用户画像 — 康同学\|张同学\|大三团支书" -n frontend/src/pages/survey-admin/index.tsx frontend/src 2>/dev/null | head -30',
    f'cd {REMOTE_PROJECT} && docker compose build frontend',
    f'cd {REMOTE_PROJECT} && docker compose up -d frontend',
    'docker exec ai-tuanwei-frontend sh -c "grep -R \"用户画像 — 康同学\|张同学\|大三团支书\" -n /usr/share/nginx/html 2>/dev/null | head -20"',
    'docker ps --filter name=ai-tuanwei-frontend --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"',
]
for cmd in cmds:
    print('\n$ '+cmd)
    stdin, stdout, stderr=client.exec_command(cmd, timeout=900)
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            print(stdout.channel.recv(8192).decode('utf-8','replace'), end='')
        if stderr.channel.recv_stderr_ready():
            print(stderr.channel.recv_stderr(8192).decode('utf-8','replace'), end='', file=sys.stderr)
    while stdout.channel.recv_ready(): print(stdout.channel.recv(8192).decode('utf-8','replace'), end='')
    while stderr.channel.recv_stderr_ready(): print(stderr.channel.recv_stderr(8192).decode('utf-8','replace'), end='', file=sys.stderr)
    rc=stdout.channel.recv_exit_status()
    print(f'\n(exit {rc})')
    if rc != 0:
        client.close()
        raise SystemExit(rc)
client.close()
print('\nfull frontend deploy done')
