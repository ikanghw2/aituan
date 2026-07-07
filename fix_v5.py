#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix v5: renumber remaining Part 3 headings and add missing sections."""
from docx import Document

doc = Document(r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx')

# Find ALL paragraphs and their text for debugging
targets = []
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    # Search for key Chinese text patterns in the Part 3 area
    for kw in ['设计评估方案', '技术创新与展望', '核心创新点', '后续迭代', '社会价值', '技术实现方案']:
        if kw in t and i > 50:
            targets.append((i, p.style.name if p.style else '', t[:60]))

print("=== Found targets ===")
for idx, style, text in targets:
    print(f'[{idx}] ({style}) {text}')

# Now fix the numbering
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if i <= 50: continue

    # Fix heading numbers in Part 3 area
    # "六、设计评估方案" -> "七、设计评估方案"
    if '设计评估方案' in t:
        for r in p.runs:
            if '六、' in r.text:
                r.text = r.text.replace('六、', '七、', 1)
                print(f'[FIX] [{i}] 六、设计评估方案 -> 七、设计评估方案')
                break

    # "七、技术创新与展望" -> "八、技术创新与展望"
    if '技术创新与展望' in t:
        for r in p.runs:
            if '七、' in r.text:
                r.text = r.text.replace('七、', '八、', 1)
                print(f'[FIX] [{i}] 七、技术创新与展望 -> 八、技术创新与展望')
                break

    # "六、设计验证" (Heading 1) -> rename to mark Part 3
    # This is the Part 3 divider, should become "五、" after UCD section
    if '设计验证' in t and p.style and 'Heading' in p.style.name:
        # Check if it's the Part 3 divider (starts with 六)
        if t.startswith('六、') or t.startswith('第三部分'):
            for r in p.runs:
                if '六' in r.text and '设计验证' in r.text:
                    r.text = r.text.replace('六', '五', 1)
                    print(f'[FIX] [{i}] Part 3 heading: 六->五')
                    break

    # Renumber 6.x -> 7.x (but only in Part 3, after the new UCD section)
    if t.startswith('6.') and len(t) > 2 and i > 180:
        for r in p.runs:
            if '6.' in r.text:
                r.text = r.text.replace('6.', '7.', 1)
                print(f'[FIX] [{i}] {t[:30]} -> 7.x')
                break

    # Renumber 7.x -> 8.x
    if t.startswith('7.') and len(t) > 2 and i > 180:
        for r in p.runs:
            if '7.' in r.text:
                r.text = r.text.replace('7.', '8.', 1)
                print(f'[FIX] [{i}] {t[:30]} -> 8.x')
                break

# Also check and fix "七、社会价值分析"
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if '社会价值分析' in t and i > 50:
        for r in p.runs:
            if '七、' in r.text:
                r.text = r.text.replace('七、', '八、', 1)
                print(f'[FIX] [{i}] 七、社会价值分析 -> 八、社会价值分析')
                break

# Also fix "六、设计验证" if it exists as Normal paragraph in the UCD area
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t == '六、设计验证' and i > 50:
        # This is the duplicate in the UCD insertion area
        print(f'[INFO] [{i}] Found duplicate "六、设计验证" at line {i}')

output_path = r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx'
doc.save(output_path)
print(f'\nSaved to {output_path}')
