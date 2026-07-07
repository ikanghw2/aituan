#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, PathPatch
from matplotlib.path import Path
import matplotlib.patheffects as pe

BASE = r'D:\大学学习\vscode\AI+团建'
OUT_DIR = os.path.join(BASE, 'report_images')
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, 'five_innovations_pptgen.png')

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

fig = plt.figure(figsize=(16, 9), dpi=200)
ax = plt.axes([0, 0, 1, 1])
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.axis('off')

# Background gradient-like layered shapes
fig.patch.set_facecolor('#f7fbff')
ax.add_patch(FancyBboxPatch((0, 0), 16, 9, boxstyle='square,pad=0', facecolor='#f7fbff', edgecolor='none'))
ax.add_patch(Circle((13.8, 7.7), 3.3, facecolor='#d8ecff', alpha=0.55, edgecolor='none'))
ax.add_patch(Circle((2.0, 1.2), 2.8, facecolor='#e8f5e9', alpha=0.55, edgecolor='none'))
ax.add_patch(Circle((8.0, -0.8), 3.2, facecolor='#fff3d8', alpha=0.42, edgecolor='none'))

# Header
ax.text(0.9, 8.25, 'AI 团务管理平台', fontsize=16, color='#456', weight='bold')
ax.text(0.9, 7.72, '五大核心创新点', fontsize=34, color='#0b2f5b', weight='bold')
ax.text(0.92, 7.25, 'AI 减负 · 数据驱动 · UCD 闭环迭代', fontsize=15, color='#607080')

# Center loop visual
center = (8.0, 4.35)
ax.add_patch(Circle(center, 1.18, facecolor='white', edgecolor='#1b75d0', linewidth=2.2,
                    path_effects=[pe.withSimplePatchShadow(offset=(2, -2), alpha=0.18)]))
ax.text(center[0], center[1]+0.22, '需求', ha='center', va='center', fontsize=18, color='#0b2f5b', weight='bold')
ax.text(center[0], center[1]-0.12, '研发', ha='center', va='center', fontsize=18, color='#0b2f5b', weight='bold')
ax.text(center[0], center[1]-0.50, '反馈迭代闭环', ha='center', va='center', fontsize=11, color='#1b75d0', weight='bold')

# Curved arrows around center
for angle, color in [(35, '#1b75d0'), (155, '#25a55f'), (275, '#f59e0b')]:
    import numpy as np
    theta = np.linspace(np.deg2rad(angle), np.deg2rad(angle+70), 40)
    r = 1.62
    xs = center[0] + r*np.cos(theta)
    ys = center[1] + r*np.sin(theta)
    ax.plot(xs, ys, color=color, linewidth=2.4, alpha=0.85)
    ax.annotate('', xy=(xs[-1], ys[-1]), xytext=(xs[-2], ys[-2]),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=2.4))

cards = [
    ('01', 'AI 全流程赋能团务工作', '6类 Prompt 模板覆盖策划、文书、通知、总结归档，释放团支书事务性工作负担。', '#1b75d0', (0.9, 5.45)),
    ('02', '知识库 + RAG Agent 经验传承', '沉淀政策文件、历史活动与工作模板，解决换届后“从头摸索”的长期痛点。', '#25a55f', (0.9, 3.35)),
    ('03', 'PPT 双模式生成引擎', 'SVG 可编辑模式 + gpt-image-2 视觉模式，满足日常修改与展示汇报两类需求。', '#7c3aed', (5.55, 1.05)),
    ('04', '企业微信原生集成', '打通消息推送、OAuth 登录与群机器人，实现低学习成本、可追踪触达。', '#0ea5a4', (10.45, 3.35)),
    ('05', '需求—研发—反馈—迭代闭环', '需求与意见线上采集，按 UCD 7步法分析展示，再驱动研发实现和持续迭代。', '#f59e0b', (10.45, 5.45)),
]

def add_card(num, title, body, color, xy):
    x, y = xy
    w, h = 4.65, 1.55
    card = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.08,rounding_size=0.12',
                          facecolor='white', edgecolor=color, linewidth=1.7,
                          path_effects=[pe.withSimplePatchShadow(offset=(2, -2), alpha=0.12)])
    ax.add_patch(card)
    ax.add_patch(Circle((x+0.43, y+h-0.38), 0.27, facecolor=color, edgecolor='none'))
    ax.text(x+0.43, y+h-0.38, num, ha='center', va='center', fontsize=11, color='white', weight='bold')
    ax.text(x+0.82, y+h-0.31, title, ha='left', va='center', fontsize=13.2, color='#16324f', weight='bold')
    wrapped = '\n'.join(textwrap.wrap(body, width=26))
    ax.text(x+0.24, y+0.54, wrapped, ha='left', va='center', fontsize=10.8, color='#4c5b66', linespacing=1.32)

for c in cards:
    add_card(*c)

# Connect card pointers to center
connects = [((5.55, 6.2), (6.72, 4.9), '#1b75d0'),
            ((5.55, 4.1), (6.78, 4.08), '#25a55f'),
            ((7.9, 2.6), (8.0, 3.15), '#7c3aed'),
            ((10.45, 4.1), (9.24, 4.08), '#0ea5a4'),
            ((10.45, 6.2), (9.25, 4.9), '#f59e0b')]
for (x1,y1),(x2,y2),color in connects:
    ax.annotate('', xy=(x2,y2), xytext=(x1,y1), arrowprops=dict(arrowstyle='->', color=color, lw=1.5, alpha=0.65))

# Footer process strip
strip = FancyBboxPatch((1.2, 0.34), 13.6, 0.42, boxstyle='round,pad=0.05,rounding_size=0.2',
                       facecolor='#0b2f5b', edgecolor='none', alpha=0.92)
ax.add_patch(strip)
ax.text(8, 0.55, '需求采集 → UCD 7步法分析 → 研发实现 → 意见反馈 → 再迭代',
        ha='center', va='center', fontsize=13, color='white', weight='bold')

plt.savefig(OUT, bbox_inches='tight', pad_inches=0, facecolor=fig.get_facecolor())
plt.close(fig)
print(OUT)
