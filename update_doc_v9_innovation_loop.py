#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding='utf-8')
BASE=r'D:\大学学习\vscode\AI+团建'
INPUT=os.path.join(BASE,'AI团务管理平台-项目阐述报告_校赛版_v8.docx')
OUTPUT=os.path.join(BASE,'AI团务管理平台-项目阐述报告_校赛版_v9.docx')

def set_run_font(run, size=10.5, bold=False):
    run.font.size=Pt(size)
    run.font.name='Times New Roman'
    run.bold=bold
    rPr=run._element.find(qn('w:rPr'))
    if rPr is None:
        rPr=run._element.makeelement(qn('w:rPr'), {})
        run._element.insert(0,rPr)
    rf=rPr.find(qn('w:rFonts'))
    if rf is None:
        rf=rPr.makeelement(qn('w:rFonts'), {})
        rPr.append(rf)
    rf.set(qn('w:eastAsia'),'宋体')
    rf.set(qn('w:ascii'),'Times New Roman')
    rf.set(qn('w:hAnsi'),'Times New Roman')

def set_p(p,text,size=10.5,bold=False):
    p.clear()
    r=p.add_run(text)
    set_run_font(r,size,bold)
    pPr=p._element.get_or_add_pPr()
    sp=pPr.find(qn('w:spacing'))
    if sp is None:
        sp=p._element.makeelement(qn('w:spacing'), {})
        pPr.append(sp)
    sp.set(qn('w:line'),'360')
    sp.set(qn('w:lineRule'),'auto')
    sp.set(qn('w:after'),'80')

def add_after(ref_p,text,size=10.5,bold=False):
    new=ref_p._element.__copy__()
    # remove all content except pPr
    for child in list(new):
        tag=child.tag.split('}')[-1]
        if tag!='pPr':
            new.remove(child)
    ref_p._element.addnext(new)
    # find paragraph object by element after document refresh impossible; use xml element directly
    from docx.text.paragraph import Paragraph
    p=Paragraph(new, ref_p._parent)
    set_p(p,text,size,bold)
    return p

doc=Document(INPUT)

# 1. 创新点总览：四大 -> 五大，并在第四后新增第五
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t=='本平台围绕"AI 减负，数据驱动"的核心理念，形成了以下四大核心创新点：':
        set_p(p,'本平台围绕"AI 减负，数据驱动"的核心理念，形成了以下五大核心创新点：')
        print('updated innovation intro', i)
    if t=='创新点四：企业微信原生集成':
        # find content paragraph after it and insert after content
        content=doc.paragraphs[i+1]
        p1=add_after(content,'创新点五：需求—研发—意见反馈—迭代的闭环管理模式',size=11,bold=True)
        add_after(p1,'平台将需求收集、意见反馈和迭代验证全部线上化：用户在系统内提交需求与使用意见，后台自动汇总为结构化数据，并按照 UCD 7步法进行分类、聚类、优先级排序和可视化展示；研发团队依据分析结果进入开发迭代，功能上线后继续收集反馈，形成“需求采集 → UCD 分析 → 研发实现 → 意见反馈 → 再迭代”的持续闭环。',size=10.5)
        print('inserted innovation five after', i+1)
        break

# 2. 强化第七步说明
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t.startswith('将高优先级需求转化为具体设计决策') and 'UCD 闭环' in t:
        set_p(p,'将高优先级需求转化为具体设计决策：文书痛点对应 AI 文档生成，PPT 痛点对应双模式 PPT 引擎，通知触达痛点对应企业微信推送，经验断档对应知识库与 RAG Agent。后续通过线上需求收集与意见反馈入口持续采集用户数据，所有新需求和反馈均回到 UCD 7步法中进行分析展示，再进入研发排期和功能迭代，形成“需求—研发—意见反馈—再迭代”的产品闭环。')
        print('updated step seven', i)

# 3. 强化第六章持续迭代闭环机制
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t.startswith('设计验证是 UCD 流程中不可或缺的环节'):
        set_p(p,'设计验证是 UCD 流程中不可或缺的环节。本部分阐述平台如何建立“需求—研发—意见反馈—迭代”的闭环管理机制：需求与意见反馈均通过线上入口提交，系统将采集到的数据统一进入调研管理模块，并按照 UCD 7步法完成目标用户识别、问卷/反馈采集、痛点整理、用户画像、体验地图、需求优先级矩阵和设计决策验证，最终驱动研发迭代。')
        print('updated chapter six intro', i)
    if t.startswith('平台内置需求收集页面'):
        set_p(p,'平台内置需求收集与意见反馈入口，用户可在线提交需求、问题、改进建议和使用场景；系统自动分类标签、统计热度并追踪状态（待评估→研究中→开发中→已上线），让需求来源、研发进度和反馈结果可追溯。')
        print('updated 6.1', i)
    if t.startswith('需求经 7 种 UCD 方法交叉验证'):
        set_p(p,'采集到的需求与意见反馈不直接进入开发，而是统一按照 UCD 7步法进行分析展示：明确用户与场景、采集数据、整理痛点、构建画像、绘制体验地图、建立优先级矩阵、形成设计决策。该过程保证每次迭代都有真实数据支撑。')
        print('updated 6.2', i)
    if t.startswith('建立五步迭代闭环'):
        set_p(p,'建立五步迭代闭环：① 线上需求/意见采集（用户提交需求与反馈）→ ② UCD 7步法分析展示（调研管理模块形成图表与矩阵）→ ③ 研发实现（高优先级需求进入开发）→ ④ 上线验证（行为数据+用户反馈验证效果）→ ⑤ 再迭代（反馈结果进入下一轮需求池）。')
        print('updated 6.3', i)

# 4. 更新具体步骤文本
replacements={
    '[① 需求采集] 用户在需求收集页面提交需求 → 系统自动分类归并 → 后台生成需求热度排行':'[① 需求采集] 用户在线提交需求与意见反馈 → 系统自动分类归并 → 后台生成需求热度排行',
    '[② 研究验证] 运用 7 种 UCD 方法对需求进行分析验证 → 确认需求优先级':'[② UCD 分析] 按 UCD 7步法对需求与反馈进行分析展示 → 确认需求优先级',
    '[③ 设计开发] 高优先级需求进入开发流程 → 基于研究结果设计方案 → 快速原型开发':'[③ 研发实现] 高优先级需求进入研发流程 → 基于研究结果设计方案 → 快速原型开发',
    '[⑤ 反馈循环] 验证结果反馈到下一轮迭代 → 持续采集新需求':'[⑤ 反馈迭代] 上线反馈进入下一轮需求池 → 持续优化功能与体验',
}
for p in doc.paragraphs:
    t=p.text.strip()
    if t in replacements:
        set_p(p,replacements[t])

# 5. 更新总结句
for i,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if t.startswith('这一闭环机制确保平台的每个功能都来源于真实用户需求'):
        set_p(p,'这一闭环机制确保平台的每个功能都来源于真实线上需求，每项设计决策都经过 UCD 7步法分析验证，每次研发迭代都有明确的数据支撑与反馈来源，形成可持续演进的产品创新机制。')
        print('updated loop summary', i)

doc.save(OUTPUT)
print('saved',OUTPUT)
