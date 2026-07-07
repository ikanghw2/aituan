#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 v6 版本：
1. 在 v5 基础上，在 2.2 节末尾插入 UCD 需求-方法对应关系图（matplotlib 绘制）
2. 精简 6.1-6.3 内容
3. 遵循 Word报告格式.docx 规范
"""
import os, sys, io
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.path import Path
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

OUTPUT_DIR = r'D:\大学学习\vscode\AI+团建'
V5_PATH = os.path.join(OUTPUT_DIR, 'AI团务管理平台-项目阐述报告_校赛版_v5.docx')
OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'AI团务管理平台-项目阐述报告_校赛版_v6.docx')
IMG_DIR = os.path.join(OUTPUT_DIR, 'report_images')

# ── 样式工具 ──────────────────────────────────────────────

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

def make_paragraph_element(text='', font_name='宋体', size=10.5, bold=False,
                           spacing_before=0, spacing_after=3, alignment=None):
    np = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:before'), str(int(spacing_before * 20)))
    sp.set(qn('w:after'), str(int(spacing_after * 20)))
    lnSp = OxmlElement('w:lineSpacing')
    lnSp.set(qn('w:line'), '360')
    lnSp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)
    pPr.append(lnSp)
    if alignment:
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), alignment)
        pPr.append(jc)
    np.append(pPr)
    if text:
        r = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), font_name)
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rFonts.set(qn('w:hAnsi'), 'Times New Roman')
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), str(int(size * 2)))
        rPr.append(rFonts)
        rPr.append(sz)
        if bold:
            b = OxmlElement('w:b')
            rPr.append(b)
        r.append(rPr)
        t = OxmlElement('w:t')
        t.text = text
        t.set(qn('xml:space'), 'preserve')
        r.append(t)
        np.append(r)
    return np

def insert_element_after(ref_elem, new_elem):
    ref_elem.addnext(new_elem)
    return new_elem

# ── 生成 UCD 关系图（matplotlib） ──────────────────────

def generate_ucd_chart():
    """使用 matplotlib 绘制 UCD 需求-方法-设计决策关系图"""
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis('off')
    fig.patch.set_facecolor('#f8f9fa')

    # ── 标题栏 ──
    title_rect = mpatches.FancyBboxPatch((0, 5.7), 11, 0.5, boxstyle="round,pad=0.05",
                                          facecolor='#1a73e8', edgecolor='none')
    ax.add_patch(title_rect)
    ax.text(5.5, 5.95, 'UCD 需求收集 → 研究方法 → 设计决策 映射图',
            ha='center', va='center', fontsize=13, fontweight='bold', color='white',
            fontfamily='SimHei')

    # ── 阶段标签 ──
    ax.text(1.5, 5.5, '▼ 需求收集（6项）', ha='center', fontsize=9, color='#1a73e8', fontweight='bold', fontfamily='SimHei')
    ax.text(5.5, 5.5, '▼ UCD 研究方法（7种）', ha='center', fontsize=9, color='#e37400', fontweight='bold', fontfamily='SimHei')
    ax.text(9.5, 5.5, '▼ 设计决策', ha='center', fontsize=9, color='#188038', fontweight='bold', fontfamily='SimHei')

    # ── 6个需求（左侧） ──
    needs = [
        ('需求1', '文书工作繁重'),
        ('需求2', '消息触达低效'),
        ('需求3', '数据管理分散'),
        ('需求4', '工作衔接困难'),
        ('需求5', 'PPT高频需求'),
        ('需求6', '学习形式单一'),
    ]
    y_positions = np.linspace(5.0, 1.2, 6)

    for (title, desc), y in zip(needs, y_positions):
        rect = mpatches.FancyBboxPatch((0.2, y-0.35), 2.6, 0.7, boxstyle="round,pad=0.08",
                                        facecolor='#e8f0fe', edgecolor='#1a73e8', linewidth=1.2)
        ax.add_patch(rect)
        ax.text(1.5, y+0.12, title, ha='center', va='center', fontsize=8, fontweight='bold',
                color='#1a73e8', fontfamily='SimHei')
        ax.text(1.5, y-0.12, desc, ha='center', va='center', fontsize=7.5,
                color='#333333', fontfamily='SimSun')

    # ── 7种UCD方法（中间） ──
    methods = [
        '① 用户访谈', '② 问卷调查', '③ 竞品分析',
        '④ 亲和力图', '⑤ 用户画像', '⑥ 体验地图', '⑦ 任务分析'
    ]
    m_y_positions = np.linspace(5.0, 1.8, 7)

    for method, y in zip(methods, m_y_positions):
        rect = mpatches.FancyBboxPatch((3.6, y-0.25), 1.8, 0.5, boxstyle="round,pad=0.12",
                                        facecolor='#fef7e0', edgecolor='#e37400', linewidth=1)
        ax.add_patch(rect)
        ax.text(4.5, y, method, ha='center', va='center', fontsize=8, fontweight='bold',
                color='#e37400', fontfamily='SimHei')

    # 方法聚合虚线框
    dash_rect = mpatches.FancyBboxPatch((5.6, 1.5), 1.1, 3.8, boxstyle="round,pad=0.1",
                                          facecolor='none', edgecolor='#e37400',
                                          linewidth=1, linestyle='--')
    ax.add_patch(dash_rect)
    ax.text(6.15, 3.4, 'UCD\n方法\n体系\n交叉\n验证', ha='center', va='center',
            fontsize=7, color='#e37400', fontfamily='SimHei', rotation=0)

    # ── 6个设计决策（右侧） ──
    designs = [
        ('AI 文档生成', '6类Prompt模板'),
        ('企微消息推送', '精准推送·阅读回执'),
        ('14张核心表', '统一关系模型'),
        ('知识库数字化', 'RAG检索增强'),
        ('双模式PPT引擎', 'SVG+gpt-image-2'),
        ('每日一学', 'AI生成·打卡统计'),
    ]

    for (title, desc), y in zip(designs, y_positions):
        rect = mpatches.FancyBboxPatch((7.8, y-0.35), 3.0, 0.7, boxstyle="round,pad=0.08",
                                        facecolor='#e6f4ea', edgecolor='#188038', linewidth=1.2)
        ax.add_patch(rect)
        ax.text(9.3, y+0.12, title, ha='center', va='center', fontsize=8.5, fontweight='bold',
                color='#188038', fontfamily='SimHei')
        ax.text(9.3, y-0.12, desc, ha='center', va='center', fontsize=7,
                color='#333333', fontfamily='SimSun')

    # ── 箭头连接 ──
    # 需求 → UCD方法
    arrow_props = dict(arrowstyle='->', color='#5B6770', lw=1.2)
    for y in y_positions:
        ax.annotate('', xy=(3.5, y), xytext=(2.85, y),
                    arrowprops=arrow_props, clip_on=False)

    # UCD → 设计决策
    arrow_props2 = dict(arrowstyle='->', color='#1a73e8', lw=1.2)
    for y in y_positions:
        ax.annotate('', xy=(7.7, y), xytext=(6.75, y),
                    arrowprops=arrow_props2, clip_on=False)

    # ── 底部总结栏 ──
    bottom_rect = mpatches.FancyBboxPatch((2.5, 0.15), 6, 0.6, boxstyle="round,pad=0.1",
                                           facecolor='#1a73e8', alpha=0.9, edgecolor='none')
    ax.add_patch(bottom_rect)
    ax.text(5.5, 0.45, '需求采集 → UCD 方法验证 → 设计决策 → 开发实现 → 用户验证（全链路 UCD 闭环）',
            ha='center', va='center', fontsize=10, fontweight='bold', color='white',
            fontfamily='SimHei')

    plt.tight_layout()
    img_path = os.path.join(IMG_DIR, 'ucd_requirement_map.png')
    os.makedirs(IMG_DIR, exist_ok=True)
    fig.savefig(img_path, dpi=200, bbox_inches='tight', facecolor='#f8f9fa')
    plt.close(fig)
    print(f'  Chart saved to {img_path}')
    return img_path


# ── 主流程 ────────────────────────────────────────────────

def main():
    doc = Document(V5_PATH)

    # ================================================================
    # 1. 生成 UCD 图表
    # ================================================================
    print('[1/4] 生成 UCD 关系图...')
    chart_path = generate_ucd_chart()

    # ================================================================
    # 2. 定位 2.2 节末尾，插入图表
    # ================================================================
    print('[2/4] 在 2.2 节末尾插入图表...')

    # Find the last paragraph before 2.3 (skip TOC area, i > 50)
    idx_2_3 = None
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if i <= 50: continue  # Skip TOC
        if '2.3' in t and '用户画像' in t:
            idx_2_3 = i
            break

    if idx_2_3 is None:
        print('  ERROR: Cannot find 2.3 section')
        return

    # Find the last meaningful paragraph of 2.2 (before 2.3)
    last_2_2 = None
    for i in range(idx_2_3 - 1, max(50, idx_2_3 - 15), -1):
        t = doc.paragraphs[i].text.strip()
        if t:
            last_2_2 = i
            break

    if last_2_2 is None:
        last_2_2 = idx_2_3 - 1

    ref_elem = doc.paragraphs[last_2_2]._element
    print(f'  Last 2.2 paragraph at index {last_2_2}: "{doc.paragraphs[last_2_2].text.strip()[:50]}"')

    # Insert: empty line → image → figure title
    empty1 = make_paragraph_element('', size=4, spacing_before=3, spacing_after=3)
    insert_element_after(ref_elem, empty1)

    # Image paragraph
    img_para_elem = make_paragraph_element('', size=4, spacing_before=3, spacing_after=3, alignment='center')
    insert_element_after(empty1, img_para_elem)

    # Add image to the paragraph - find the docx paragraph object
    img_para = None
    for p in doc.paragraphs:
        if p._element is img_para_elem:
            img_para = p
            break

    if img_para:
        run = img_para.add_run()
        run.add_picture(chart_path, width=Inches(5.8))
        # Ensure center alignment
        pPr = img_para._element.find(qn('w:pPr'))
        if pPr is None:
            pPr = OxmlElement('w:pPr')
            img_para._element.insert(0, pPr)
        # Check if jc exists
        existing_jc = pPr.find(qn('w:jc'))
        if existing_jc is not None:
            pPr.remove(existing_jc)
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), 'center')
        pPr.append(jc)
        print('  Image inserted into document')

    # Figure caption
    cap_elem = make_paragraph_element('图2-1  UCD 需求收集 → 研究方法 → 设计决策 映射图',
                                       size=9, bold=True, spacing_before=3, spacing_after=6,
                                       alignment='center')
    insert_element_after(img_para_elem, cap_elem)
    print('  Figure caption inserted')

    # ================================================================
    # 3. 精简 6.1-6.3 内容
    # ================================================================
    print('[3/4] 精简 6.1-6.3 UCD 迭代章节内容...')

    # Find section boundaries
    section_6_1 = None
    section_6_2 = None
    section_6_3 = None
    summary_idx = None

    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if '6.1' in t and '需求收集页面' in t:
            section_6_1 = i
        if '6.2' in t and 'UCD 研究方法' in t:
            section_6_2 = i
        if '6.3' in t and '需求' in t and '闭环' in t:
            section_6_3 = i
        if '这一闭环机制确保' in t:
            summary_idx = i

    print(f'  6.1={section_6_1}, 6.2={section_6_2}, 6.3={section_6_3}, summary={summary_idx}')

    # Trim 6.1 description
    if section_6_1 and section_6_2:
        for i in range(section_6_1 + 1, section_6_2):
            p = doc.paragraphs[i]
            txt = p.text.strip()
            if txt.startswith('为建立持续的用户反馈渠道'):
                p.clear()
                r = p.add_run('平台内置需求收集页面，用户可随时提交需求（标题+描述+场景+优先级），系统自动分类标签并追踪处理状态（待评估→研究中→开发中→已上线），后台同步记录功能使用行为数据。')
                set_run_font(r, size=10)
                print(f'  Trimmed 6.1 at P{i}')
                break

    # Trim 6.2 description
    if section_6_2 and section_6_3:
        for i in range(section_6_2 + 1, section_6_3):
            p = doc.paragraphs[i]
            txt = p.text.strip()
            if txt.startswith('收集到的需求并非直接进入开发'):
                p.clear()
                r = p.add_run('需求经 7 种 UCD 方法交叉验证后排序优先级：问卷调查定量验证、用户访谈挖掘隐性需求、竞品分析明确差异化、亲和力图聚类主题、任务分析评估 AI 化潜力。')
                set_run_font(r, size=10)
                print(f'  Trimmed 6.2 at P{i}')
                break

    # Trim 6.3 description
    if section_6_3 and summary_idx:
        for i in range(section_6_3 + 1, summary_idx):
            p = doc.paragraphs[i]
            txt = p.text.strip()
            if txt.startswith('通过以上机制，我们建立了'):
                p.clear()
                r = p.add_run('建立五步迭代闭环：① 需求采集（系统自动分类归并）→ ② UCD 研究验证（7 种方法交叉分析）→ ③ 设计开发（高优先级需求进入流程）→ ④ 上线验证（行为分析+可用性测试）→ ⑤ 反馈循环（结果驱动下一轮迭代）。')
                set_run_font(r, size=10)
                print(f'  Trimmed 6.3 at P{i}')
                break

    # ================================================================
    # 4. 保存
    # ================================================================
    print(f'[4/4] 保存到 {OUTPUT_PATH}')
    doc.save(OUTPUT_PATH)
    print('\n完成！v6 已生成')


if __name__ == '__main__':
    main()
