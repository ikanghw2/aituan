#!/usr/bin/env python3
"""Check current state of v5 document numbering."""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document

doc = Document(r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx')

for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if i >= 110 and i <= 230 and t:
        style = p.style.name if p.style else ''
        print(f'[{i:3d}] ({style:12s}) {t[:100]}')
