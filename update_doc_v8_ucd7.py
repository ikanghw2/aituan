#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.stdout.reconfigure(encoding='utf-8')
BASE = r'D:\大学学习\vscode\AI+团建'
INPUT = os.path.join(BASE, 'AI团务管理平台-项目阐述报告_校赛版_v7.docx')
OUTPUT = os.path.join(BASE, 'AI团务管理平台-项目阐述报告_校赛版_v8.docx')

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

def style_paragraph(p, size=10.5, bold=False, align=None):
    if align is not None:
        p.alignment = align
    pPr = p._element.get_or_add_pPr()
    spacing = pPr.find(qn('w:spacing'))
    if spacing is None:
        spacing = OxmlElement('w:spacing')
        pPr.append(spacing)
    spacing.set(qn('w:line'), '360')
    spacing.set(qn('w:lineRule'), 'auto')
    spacing.set(qn('w:after'), '80')
    for r in p.runs:
        set_run_font(r, size=size, bold=bold)

def set_para_text(p, text, size=10.5, bold=False, align=None):
    p.clear()
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold)
    style_paragraph(p, size=size, bold=bold, align=align)

def make_p(text='', size=10.5, bold=False, align=None):
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:line'), '360')
    spacing.set(qn('w:lineRule'), 'auto')
    spacing.set(qn('w:after'), '80')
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

def add_after(ref, elem):
    ref.addnext(elem)
    return elem

def remove_element(elem):
    parent = elem.getparent()
    if parent is not None:
        parent.remove(elem)

def add_placeholder(ref, title):
    box = add_after(ref, make_p('【图片占位：请在此处手工插入“' + title + '”】', size=10.5, bold=True, align='center'))
    pPr = box.find(qn('w:pPr'))
    if pPr is None:
        pPr = OxmlElement('w:pPr')
        box.insert(0, pPr)
    borders = OxmlElement('w:pBdr')
    for name in ['top', 'left', 'bottom', 'right']:
        b = OxmlElement(f'w:{name}')
        b.set(qn('w:val'), 'dashed')
        b.set(qn('w:sz'), '8')
        b.set(qn('w:space'), '4')
        b.set(qn('w:color'), '999999')
        borders.append(b)
    pPr.append(borders)
    cap = add_after(box, make_p(title, size=9, bold=True, align='center'))
    return cap

doc = Document(INPUT)

# locate body 2.1 and 2.2
idx_21 = idx_22 = None
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if i > 50 and t.startswith('2.1') and 'UCD' in t:
        idx_21 = i
    if i > 50 and t.startswith('2.2') and '关键用户洞察' in t:
        idx_22 = i
        break
if idx_21 is None or idx_22 is None:
    raise RuntimeError(f'Cannot locate sections: 2.1={idx_21}, 2.2={idx_22}')

# remove old content between 2.1 heading and 2.2 heading
heading_elem = doc.paragraphs[idx_21]._element
for p in list(doc.paragraphs[idx_21 + 1:idx_22]):
    remove_element(p._element)

ref = heading_elem
content = [
    ('本项目将“调研管理”中的需求分析纳入 UCD（User-Centered Design，以用户为中心的设计）流程，按照 7 步法完成从真实用户反馈到产品功能决策的转化。问卷面向 6 个学校的团支书发放，共回收有效问卷 8 份，围绕任职时长、周均工作投入、平台使用、核心痛点和 AI 功能需求进行采集。', False),
    ('第一步：明确目标用户与使用场景', True),
    ('目标用户为高校基层团支书，典型场景包括团日活动策划、会议通知、材料撰写、团员数据管理、活动总结归档和述职汇报。该步骤明确“谁在什么场景下遇到什么问题”，为后续调研限定边界。', False),
    ('第二步：开展问卷调查与数据采集', True),
    ('通过调研管理模块向 6 个学校的团支书发放问卷，收集受访者基本信息、团务工作投入、现有工具使用情况、痛点选择和期望 AI 功能。该步骤形成原始需求数据，是后续分析的事实基础。', False),
    ('第三步：整理痛点与需求数据', True),
    ('对问卷结果进行统计汇总，识别高频痛点。调研结果显示，文书撰写耗时、PPT 制作压力、缺乏数字化工具是主要痛点；AI 文档生成、AI PPT 生成、智能通知推送是优先级最高的功能需求。', False),
]
for text, bold in content:
    ref = add_after(ref, make_p(text, size=10.5 if not bold else 11, bold=bold))

ref = add_placeholder(ref, '图2-1  调研管理问卷结果统计图（手工插入）')

more = [
    ('第四步：构建用户画像', True),
    ('结合问卷结果与研发者本人真实团务经历，构建“康同学”用户画像：大一团支书、研发者本人、任职认知 6-12 个月，具备一线团务工作与系统开发双重视角。该画像用于统一团队对目标用户和真实工作流程的理解。', False),
]
for text, bold in more:
    ref = add_after(ref, make_p(text, size=10.5 if not bold else 11, bold=bold))

ref = add_placeholder(ref, '图2-2  用户画像图（手工插入）')

more2 = [
    ('第五步：绘制用户体验地图', True),
    ('以团日活动为典型任务，梳理“接收任务—策划方案—发布通知—收集反馈—活动执行—总结归档—工作汇报”的完整旅程，标记每个阶段的情绪变化、操作阻塞点与 AI 介入机会。', False),
]
for text, bold in more2:
    ref = add_after(ref, make_p(text, size=10.5 if not bold else 11, bold=bold))

ref = add_placeholder(ref, '图2-3  用户体验地图（手工插入）')

more3 = [
    ('第六步：建立需求优先级矩阵', True),
    ('将用户痛点转化为功能需求，并从用户价值、出现频次、实现可行性、AI 赋能程度四个维度排序。最终确定 AI 文档生成、AI PPT 生成、智能通知推送、知识库沉淀和数据统一管理为核心功能方向。', False),
]
for text, bold in more3:
    ref = add_after(ref, make_p(text, size=10.5 if not bold else 11, bold=bold))

ref = add_placeholder(ref, '图2-4  需求优先级矩阵（手工插入）')

more4 = [
    ('第七步：形成设计决策与验证闭环', True),
    ('将高优先级需求转化为具体设计决策：文书痛点对应 AI 文档生成，PPT 痛点对应双模式 PPT 引擎，通知触达痛点对应企业微信推送，经验断档对应知识库与 RAG Agent。后续通过平台内置需求收集页面持续获取反馈，形成“需求采集—研究验证—设计开发—上线验证—反馈循环”的 UCD 闭环。', False),
]
for text, bold in more4:
    ref = add_after(ref, make_p(text, size=10.5 if not bold else 11, bold=bold))

# Update TOC item text if it appears in manual TOC
for p in doc.paragraphs[:50]:
    if p.text.strip().startswith('2.1') and 'UCD' in p.text:
        set_para_text(p, '    2.1 UCD 7步法需求分析', size=10.5)

set_para_text(doc.paragraphs[idx_21], '2.1 UCD 7步法需求分析', size=11, bold=True)
doc.save(OUTPUT)
print(f'saved {OUTPUT}')
