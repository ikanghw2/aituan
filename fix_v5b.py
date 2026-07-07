#!/usr/bin/env python3
"""Fix v5 numbering: UCD subsections 8.x→6.x, 六、设计验证→七、设计验证"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document

doc = Document(r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx')

for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()

    # Fix 8.1 → 6.1, 8.2 → 6.2, 8.3 → 6.3 (UCD subsections)
    if t.startswith('8.') and len(t) > 2:
        for r in p.runs:
            if '8.' in r.text:
                r.text = r.text.replace('8.', '6.', 1)
                print(f'[FIX] [{i}] {t[:40]}... → 6.x')
                break

    # Fix "六、设计验证" → "七、设计验证" (old Part 3 heading)
    if t == '六、设计验证' and p.style and 'Heading' in p.style.name:
        for r in p.runs:
            if '六' in r.text:
                r.text = r.text.replace('六', '七', 1)
                print(f'[FIX] [{i}] 六、设计验证 → 七、设计验证')
                break

output_path = r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx'
doc.save(output_path)
print(f'\nSaved to {output_path}')
