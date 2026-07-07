#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch v5: fix remaining numbering issues in Part 3 area."""
from docx import Document

doc = Document(r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx')

# Print all paragraphs around Part 3 area for debugging
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if i >= 180 and t:
        style = p.style.name if p.style else ''
        print(f'[{i}] ({style}) {t[:80]}')
