#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(r'd:/大学学习/vscode/AI+团建')
INPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9.docx'
OUTPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9_格式规范版.docx'

doc = Document(INPUT)

CN_FONT = '宋体'
EN_FONT = 'Times New Roman'
HEI_FONT = '黑体'
KAI_FONT = '楷体'
BODY_SIZE = 12


def set_run_font(run, size=BODY_SIZE, cn=CN_FONT, en=EN_FONT, bold=None):
    run.font.name = en
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.rFonts
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)


def style_paragraph(p, size=BODY_SIZE, cn=CN_FONT, en=EN_FONT, bold=False, first_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, line_pt=28.9):
    fmt = p.paragraph_format
    fmt.alignment = align
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(line_pt)
    fmt.first_line_indent = Pt(24) if first_indent else None
    for run in p.runs:
        set_run_font(run, size=size, cn=cn, en=en, bold=bold)


def ensure_style(name, size, cn, bold=True, before=12, after=6):
    style = doc.styles[name]
    style.font.name = EN_FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    rPr = style._element.get_or_add_rPr()
    rFonts = rPr.rFonts
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), cn)
    rFonts.set(qn('w:ascii'), EN_FONT)
    rFonts.set(qn('w:hAnsi'), EN_FONT)
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(28.9)
    pf.first_line_indent = None
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT


for section in doc.sections:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3.7)
    section.bottom_margin = Cm(3.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.6)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.75)

ensure_style('Normal', BODY_SIZE, CN_FONT, bold=False, before=0, after=6)
ensure_style('Heading 1', 16, HEI_FONT, bold=True, before=18, after=10)
ensure_style('Heading 2', 14, KAI_FONT, bold=True, before=12, after=6)
ensure_style('Heading 3', 12, HEI_FONT, bold=True, before=8, after=4)

chapter_re = re.compile(r'^(第一部分|第二部分|第三部分|一、|二、|三、|四、|五、|六、|七、|八、|九、|十、|总结|参考文献|★\s*[一二三四五六七八九十]、)')
section_re = re.compile(r'^\d+\.\d+\s+')
sub_re = re.compile(r'^(第一步|第二步|第三步|第四步|第五步|第六步|第七步|创新点[一二三四五]|核心问题|核心发现|设计决策|创新答案|【[^】]+】)')
figure_table_re = re.compile(r'^(图\d|表\d|图 \d|表 \d|图[一二三四五六七八九十]|表[一二三四五六七八九十])')

for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if not text:
        continue

    if i <= 14:
        p.style = doc.styles['Normal']
        if text in ['AI 团务管理平台', '项目阐述报告']:
            style_paragraph(p, size=22 if text == 'AI 团务管理平台' else 20, cn=HEI_FONT, en=EN_FONT, bold=True, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=10, line_pt=32)
        elif '━' in text:
            style_paragraph(p, size=10.5, cn=CN_FONT, en=EN_FONT, bold=False, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=6, line_pt=18)
        elif text == '目  录':
            p.style = doc.styles['Heading 1']
            style_paragraph(p, size=16, cn=HEI_FONT, en=EN_FONT, bold=True, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=18, after=12)
        else:
            style_paragraph(p, size=12, cn=CN_FONT, en=EN_FONT, bold=False, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=6)
        continue

    if 15 <= i <= 48:
        p.style = doc.styles['Normal']
        level_indent = 0
        if section_re.match(text):
            level_indent = 24
        elif chapter_re.match(text):
            level_indent = 12
        fmt = p.paragraph_format
        fmt.first_line_indent = None
        fmt.left_indent = Pt(level_indent)
        fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(3)
        fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        fmt.line_spacing = Pt(20)
        for run in p.runs:
            set_run_font(run, size=11, cn=CN_FONT, en=EN_FONT, bold=False)
        continue

    if chapter_re.match(text):
        p.style = doc.styles['Heading 1']
        style_paragraph(p, size=16, cn=HEI_FONT, en=EN_FONT, bold=True, first_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=18, after=10)
    elif section_re.match(text):
        p.style = doc.styles['Heading 2']
        style_paragraph(p, size=14, cn=KAI_FONT, en=EN_FONT, bold=True, first_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=12, after=6)
    elif sub_re.match(text):
        p.style = doc.styles['Heading 3']
        style_paragraph(p, size=12, cn=HEI_FONT, en=EN_FONT, bold=True, first_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=8, after=4)
    elif figure_table_re.match(text):
        p.style = doc.styles['Normal']
        style_paragraph(p, size=10.5, cn=CN_FONT, en=EN_FONT, bold=False, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=6, line_pt=20)
    else:
        p.style = doc.styles['Normal']
        style_paragraph(p, size=BODY_SIZE, cn=CN_FONT, en=EN_FONT, bold=False, first_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tcMar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')


for table in doc.tables:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = None
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                p.paragraph_format.line_spacing = Pt(18)
                for run in p.runs:
                    set_run_font(run, size=10.5, cn=CN_FONT, en=EN_FONT, bold=True if r_idx == 0 else None)


def clear_paragraph(p):
    for child in list(p._p):
        p._p.remove(child)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run('第 ')
    set_run_font(run, size=10.5, cn=CN_FONT, en=EN_FONT)
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'PAGE'
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    text = OxmlElement('w:t')
    text.text = '1'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    r = paragraph.add_run()
    r._r.append(fld_begin)
    r._r.append(instr)
    r._r.append(fld_sep)
    r._r.append(text)
    r._r.append(fld_end)
    set_run_font(r, size=10.5, cn=CN_FONT, en=EN_FONT)
    run2 = paragraph.add_run(' 页')
    set_run_font(run2, size=10.5, cn=CN_FONT, en=EN_FONT)


for section in doc.sections:
    footer = section.footer
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    clear_paragraph(p)
    add_page_number(p)

doc.core_properties.title = 'AI团务管理平台-项目阐述报告（格式规范版）'
doc.core_properties.author = 'Claude'

doc.save(OUTPUT)
print(OUTPUT)
