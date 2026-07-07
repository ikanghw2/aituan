#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(r'd:/大学学习/vscode/AI+团建')
INPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9_格式规范版_图片上下环绕.docx'
OUTPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9_目录表格图题版.docx'

CN_FONT = '宋体'
EN_FONT = 'Times New Roman'
CAPTION_SIZE = 10.5
TABLE_SIZE = 18

doc = Document(INPUT)


def set_run_font(run, size=12, cn=CN_FONT, en=EN_FONT, bold=None):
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


def clear_paragraph(p):
    for child in list(p._p):
        p._p.remove(child)


def set_text(p, text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=False, line_pt=20):
    clear_paragraph(p)
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Pt(24) if first_indent else None
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(line_pt)
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold)


def paragraph_after(p):
    new_p = OxmlElement('w:p')
    p._p.addnext(new_p)
    return Paragraph(new_p, p._parent)


def paragraph_before(p):
    new_p = OxmlElement('w:p')
    p._p.addprevious(new_p)
    return Paragraph(new_p, p._parent)


def next_paragraph(p):
    node = p._p.getnext()
    while node is not None and node.tag != qn('w:p'):
        node = node.getnext()
    return Paragraph(node, p._parent) if node is not None else None


def is_caption_text(text):
    t = text.strip()
    return t.startswith('图') or '架构图' in t or '框架图' in t or 'AI 赋能效益预测' in t or '核心创新图' in t


def format_image_paragraph(p):
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = None
    pf.left_indent = None
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE


def format_caption(p, text):
    p.style = doc.styles['Normal']
    set_text(p, text, size=CAPTION_SIZE, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, line_pt=20)


def run_has_drawing(run_el):
    return bool(run_el.xpath('.//w:drawing'))


def extract_drawing_runs_to(src_p, dst_p):
    moved = 0
    for run_el in list(src_p._p.findall(qn('w:r'))):
        drawings = run_el.xpath('.//w:drawing')
        if not drawings:
            continue
        image_run = deepcopy(run_el)
        for child in list(image_run):
            if child.tag not in (qn('w:rPr'), qn('w:drawing')):
                image_run.remove(child)
        dst_p._p.append(image_run)
        for drawing in drawings:
            parent = drawing.getparent()
            parent.remove(drawing)
        has_content = False
        for child in run_el:
            if child.tag != qn('w:rPr'):
                has_content = True
                break
        if not has_content:
            src_p._p.remove(run_el)
        moved += 1
    return moved


def set_update_fields_on_open(document):
    settings = document.settings._element
    existing = settings.find(qn('w:updateFields'))
    if existing is None:
        existing = OxmlElement('w:updateFields')
        settings.append(existing)
    existing.set(qn('w:val'), 'true')


def add_toc_field_after(title_p):
    toc_p = paragraph_after(title_p)
    toc_p.style = doc.styles['Normal']
    toc_p.paragraph_format.first_line_indent = None
    toc_p.paragraph_format.space_before = Pt(6)
    toc_p.paragraph_format.space_after = Pt(6)
    toc_p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    r = toc_p.add_run()
    begin = OxmlElement('w:fldChar')
    begin.set(qn('w:fldCharType'), 'begin')
    begin.set(qn('w:dirty'), 'true')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    separate = OxmlElement('w:fldChar')
    separate.set(qn('w:fldCharType'), 'separate')
    placeholder = OxmlElement('w:t')
    placeholder.text = '目录：请在 Word 中右键选择“更新域”，即可生成带页码、可点击跳转的目录。'
    end = OxmlElement('w:fldChar')
    end.set(qn('w:fldCharType'), 'end')
    r._r.append(begin)
    r._r.append(instr)
    r._r.append(separate)
    r._r.append(placeholder)
    r._r.append(end)
    set_run_font(r, size=11)
    return toc_p


# Rebuild TOC: keep the title, remove old manual TOC entries, insert a Word TOC field.
paragraphs = doc.paragraphs
toc_title = None
for p in paragraphs:
    if p.text.strip() == '目  录':
        toc_title = p
        break

removed_toc = 0
if toc_title is not None:
    node = toc_title._p.getnext()
    while node is not None:
        p = Paragraph(node, toc_title._parent)
        if p.style.name == 'Heading 1' and p.text.strip().startswith('第一部分'):
            break
        nxt = node.getnext()
        node.getparent().remove(node)
        removed_toc += 1
        node = nxt
    add_toc_field_after(toc_title)
    set_update_fields_on_open(doc)

# Ensure every image is image-only paragraph followed by caption.
caption_titles = [
    '图1-1  五大核心创新点总览图',
    '图2-1  目标用户与使用场景分析图',
    '图2-2  问卷调查与数据采集图',
    '图2-3  调研管理问卷结果统计图（手工插入）',
    '图2-4  用户画像图（手工插入）',
    '图2-5  用户体验地图（手工插入）',
    '图2-6  需求优先级矩阵（手工插入）',
    '图3-1  系统总体框架图——五层架构',
    '图3-2  AI 能力架构图',
    '图3-3  信息架构图——7 大模块（ppt-generator 生成）',
    '图4-1  PPT 双模式生成引擎核心创新图',
    '图7-1  AI 赋能效益预测图',
]
image_paragraphs = [p for p in doc.paragraphs if p._element.xpath('.//w:drawing')]
captioned = 0
for idx, p in enumerate(image_paragraphs):
    title = caption_titles[idx] if idx < len(caption_titles) else f'图{idx + 1}  图片标题'
    text = p.text.strip()

    if text and is_caption_text(text):
        image_p = paragraph_before(p)
        extract_drawing_runs_to(p, image_p)
        format_image_paragraph(image_p)
        format_caption(p, title)
        captioned += 1
    elif text:
        image_p = paragraph_after(p)
        extract_drawing_runs_to(p, image_p)
        format_image_paragraph(image_p)
        cap_p = paragraph_after(image_p)
        format_caption(cap_p, title)
        captioned += 1
    else:
        format_image_paragraph(p)
        nxt = next_paragraph(p)
        if nxt is not None and nxt.text.strip() and is_caption_text(nxt.text.strip()) and not nxt._element.xpath('.//w:drawing'):
            format_caption(nxt, title)
        else:
            cap_p = paragraph_after(p)
            format_caption(cap_p, title)
        captioned += 1

# Full-width tables and 小二号 text.
section = doc.sections[0]
content_width_dxa = section.page_width.twips - section.left_margin.twips - section.right_margin.twips

for table in doc.tables:
    col_count = len(table.columns)
    if col_count == 0:
        continue
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:type'), 'dxa')
    tblW.set(qn('w:w'), str(content_width_dxa))

    col_width = content_width_dxa // col_count
    widths = [col_width] * col_count
    widths[-1] += content_width_dxa - sum(widths)

    tblGrid = table._tbl.tblGrid
    if tblGrid is None:
        tblGrid = OxmlElement('w:tblGrid')
        table._tbl.insert(0, tblGrid)
    for child in list(tblGrid):
        tblGrid.remove(child)
    for width in widths:
        gridCol = OxmlElement('w:gridCol')
        gridCol.set(qn('w:w'), str(width))
        tblGrid.append(gridCol)

    for row in table.rows:
        for c_idx, cell in enumerate(row.cells):
            cell.width = Pt(widths[min(c_idx, len(widths)-1)] / 20)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn('w:tcW'))
            if tcW is None:
                tcW = OxmlElement('w:tcW')
                tcPr.append(tcW)
            tcW.set(qn('w:type'), 'dxa')
            tcW.set(qn('w:w'), str(widths[min(c_idx, len(widths)-1)]))
            for cp in cell.paragraphs:
                cp.paragraph_format.first_line_indent = None
                cp.paragraph_format.space_before = Pt(0)
                cp.paragraph_format.space_after = Pt(3)
                cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                cp.paragraph_format.line_spacing = Pt(22)
                for run in cp.runs:
                    set_run_font(run, size=TABLE_SIZE, bold=True if row == table.rows[0] else None)

doc.save(OUTPUT)
print('removed_old_toc_paragraphs', removed_toc)
print('captioned_images', captioned)
print('table_width_dxa', content_width_dxa)
print(OUTPUT)
