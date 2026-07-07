#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:\大学学习\vscode\AI+团建'
INPUT = os.path.join(BASE, 'AI团务管理平台-项目阐述报告_校赛版_v6.docx')
OUTPUT = os.path.join(BASE, 'AI团务管理平台-项目阐述报告_校赛版_v7.docx')
CHARTS = [
    (os.path.join(BASE, 'report_images', 'p1_painpoints.png'), '图2-2  问卷调查痛点统计图'),
    (os.path.join(BASE, 'report_images', 'p1_requirements.png'), '图2-3  问卷调查功能需求统计图'),
]

def set_run_font(run, font_name='宋体', size=10.5, bold=False):
    run.font.size = Pt(size)
    run.font.name = 'Times New Roman'
    run.bold = bold
    rPr = run._element.find(qn('w:rPr'))
    if rPr is None:
        rPr = run._element.makeelement(qn('w:rPr'), {})
        run._element.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), font_name)
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')

def style_para(p, size=10.5, bold=False, align=None):
    if align:
        p.alignment = align
    pPr = p._element.get_or_add_pPr()
    spacing = pPr.find(qn('w:spacing'))
    if spacing is None:
        spacing = OxmlElement('w:spacing')
        pPr.append(spacing)
    spacing.set(qn('w:line'), '360')
    spacing.set(qn('w:lineRule'), 'auto')
    spacing.set(qn('w:after'), '60')
    for r in p.runs:
        set_run_font(r, size=size, bold=bold)

def new_p(text='', size=10.5, bold=False, align=None):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:line'), '360')
    spacing.set(qn('w:lineRule'), 'auto')
    spacing.set(qn('w:after'), '60')
    pPr.append(spacing)
    if align:
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), align)
        pPr.append(jc)
    p.append(pPr)
    if text:
        r = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), '宋体')
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rFonts.set(qn('w:hAnsi'), 'Times New Roman')
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), str(int(size * 2)))
        rPr.append(rFonts)
        rPr.append(sz)
        if bold:
            rPr.append(OxmlElement('w:b'))
        r.append(rPr)
        t = OxmlElement('w:t')
        t.text = text
        t.set(qn('xml:space'), 'preserve')
        r.append(t)
        p.append(r)
    return p

def clear_para(p):
    p.clear()
    return p

def set_para_text(p, text, size=10.5, bold=False):
    p.clear()
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold)
    style_para(p, size=size, bold=bold)

def add_after(ref, elem):
    ref.addnext(elem)
    return elem

def insert_docx_image_after(doc, ref_elem, img_path, caption):
    empty = add_after(ref_elem, new_p('', size=4))
    img_elem = add_after(empty, new_p('', size=4, align='center'))
    img_para = None
    for p in doc.paragraphs:
        if p._element is img_elem:
            img_para = p
            break
    if img_para:
        run = img_para.add_run()
        run.add_picture(img_path, width=Inches(5.4))
        img_para.alignment = 1
    cap = add_after(img_elem, new_p(caption, size=9, bold=True, align='center'))
    return cap

doc = Document(INPUT)

# 1. 修改问卷调查说明：明确6个学校团支书、有效问卷8份、根据结果数据分析
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t.startswith('本项目以 ISO 9241-210') and '有效问卷' in t:
        set_para_text(p, '本项目以 ISO 9241-210 以人为中心的设计流程为框架，综合运用 7 种 UCD 研究方法。其中，问卷调查面向 6 个学校的团支书发放，围绕任职时长、周均工作投入、平台使用、核心痛点与 AI 功能需求进行采集；共回收有效问卷 8 份，并根据问卷结果数据完成痛点统计、功能需求排序和设计决策验证。', size=10.5)
        print(f'updated survey method paragraph P{i}')
    if t.startswith('以上任务分析与问卷调查'):
        set_para_text(p, '问卷结果显示，文书撰写耗时、PPT 制作压力和缺乏数字化工具是最高频痛点；AI 文档生成、AI PPT 生成和智能通知推送并列为最高优先级需求，与任务分析结论一致。', size=10.5)
        print(f'updated survey conclusion paragraph P{i}')

# 2. 在 2.1 后插入调研管理图表（放在问卷结论之后、2.2之前）
insert_ref = None
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t.startswith('问卷结果显示'):
        insert_ref = p._element
        break
if insert_ref is not None:
    intro = add_after(insert_ref, new_p('调研管理模块已将问卷数据自动汇总为可视化图表，以下图表直接呈现本次问卷调查的核心结果：', size=10.5))
    ref = intro
    for img, cap in CHARTS:
        if os.path.exists(img):
            ref = insert_docx_image_after(doc, ref, img, cap)
            print(f'inserted chart: {cap}')
        else:
            print(f'missing chart: {img}')
else:
    print('warning: insertion reference not found')

# 3. 修改用户画像表：研发者本人康同学，大一团支书，认知/任职6-12个月
# Table 3 is the persona table in current report
persona = doc.tables[3]
updates = {
    '维度': '核心人物——康同学（研发者本人）',
    '基本信息': '大一团支书，项目研发者本人，具备一线团务工作与系统开发双重视角',
    '工作常态': '任职认知 6-12 个月，熟悉团支书基础流程，经常处理通知、文书、活动组织与材料汇总',
    '核心诉求': '减少重复事务性工作，把时间投入到活动质量提升、团员服务和产品迭代验证中',
    '技术背景': '具备一定软件开发与 AI 工具使用基础，能将自身工作痛点转化为产品需求和功能原型',
    '痛点场景': '写新闻稿、整理会议纪要、做述职 PPT 时耗时明显；换届材料和历史经验查询不够集中',
    '期望体验': '以真实团务场景驱动研发：输入要点即可生成文档/PPT，数据可追踪，经验可沉淀',
}
for row in persona.rows:
    key = row.cells[0].text.strip()
    if key in updates:
        row.cells[1].text = updates[key]

for row in persona.rows:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                set_run_font(r, size=9.5, bold=(row is persona.rows[0]))
            style_para(p, size=9.5, bold=(row is persona.rows[0]))
print('updated persona table')

# 4. 修改用户画像引导文字
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t == '基于调研设定构建典型用户画像，统一团队对目标用户的理解：':
        set_para_text(p, '基于问卷调研结果与研发者本人真实团务经历，构建“康同学”用户画像，用于统一团队对目标用户、使用场景和功能优先级的理解：', size=10.5)
        print(f'updated persona intro P{i}')
        break

doc.save(OUTPUT)
print(f'saved {OUTPUT}')
