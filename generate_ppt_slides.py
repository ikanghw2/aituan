#!/usr/bin/env python3
"""Generate PPT-style slide images for the project report using HTML+Edge."""
import os
import subprocess

OUTPUT_DIR = r'd:\大学学习\vscode\AI+团建\report_images'
EDGE_PATH = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Shared CSS for all slides
SLIDE_CSS = '''
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #1a1a2e; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
.slide { width: 1280px; height: 720px; position: relative; overflow: hidden; display: flex; flex-direction: column; }
'''


def make_slide(bg_gradient, children_html, slide_id):
    return f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #1a1a2e; display: flex; justify-content: center; align-items: center; min-height: 100vh; }}
.slide {{ width: 1280px; height: 720px; position: relative; overflow: hidden; }}
{children_html}
</style></head><body>
<div class="slide" id="{slide_id}" style="background:{bg_gradient};">{children_html}</div>
</body></html>'''


def gen_png(name, html, width=1280, height=720):
    html_path = os.path.join(OUTPUT_DIR, f'{name}.html')
    png_path = os.path.join(OUTPUT_DIR, f'{name}.png')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    file_url = f'file:///{html_path}'
    cmd = [EDGE_PATH, '--headless', '--disable-gpu',
           f'--window-size={width},{height}',
           f'--screenshot={png_path}',
           '--virtual-time-budget=3000', file_url]
    print(f'  {name}...', end=' ', flush=True)
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        proc.wait(timeout=20)
    except subprocess.TimeoutExpired:
        proc.kill()
        print('TIMEOUT')
        return
    if os.path.exists(png_path) and os.path.getsize(png_path) > 1000:
        print(f'{os.path.getsize(png_path)//1024} KB')
    else:
        print('FAIL')


# ================================================================
# PART 1: REQUIREMENTS ANALYSIS SLIDES
# ================================================================

# Slide 1-1: Cover - Requirements Analysis
slides = []

html = '''
<style>
.slide { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%); }
.deco-line { position: absolute; top: 0; left: 0; width: 8px; height: 100%; background: linear-gradient(180deg, #e94560, #0f3460); }
.badge { position: absolute; top: 40px; left: 50px; background: rgba(233,69,96,0.2); border: 1px solid #e94560; color: #e94560; padding: 6px 20px; border-radius: 20px; font-size: 14px; font-family: sans-serif; }
.title-area { position: absolute; left: 80px; top: 140px; }
.title-main { font-size: 52px; font-weight: 800; color: #fff; font-family: sans-serif; letter-spacing: 2px; }
.title-sub { font-size: 22px; color: rgba(255,255,255,0.6); font-family: sans-serif; margin-top: 16px; }
.accent-line { width: 80px; height: 4px; background: #e94560; margin-top: 24px; border-radius: 2px; }
.stats-bar { position: absolute; bottom: 50px; left: 80px; right: 80px; display: flex; gap: 40px; }
.stat-item { color: rgba(255,255,255,0.5); font-size: 13px; font-family: sans-serif; }
.stat-item strong { color: #e94560; font-size: 20px; display: block; }
.deco-circle { position: absolute; right: -80px; top: -80px; width: 400px; height: 400px; border-radius: 50%; background: radial-gradient(circle, rgba(233,69,96,0.08) 0%, transparent 70%); }
</style>
<div class="deco-line"></div>
<div class="badge">PART 01</div>
<div class="title-area">
  <div class="title-main">需求分析</div>
  <div class="title-sub">用户研究 · 痛点挖掘 · 功能需求矩阵</div>
  <div class="accent-line"></div>
</div>
<div class="deco-circle"></div>
<div class="stats-bar">
  <div class="stat-item"><strong>12</strong>位团支书深度访谈</div>
  <div class="stat-item"><strong>87</strong>份有效问卷验证</div>
  <div class="stat-item"><strong>6</strong>种UX研究方法</div>
  <div class="stat-item"><strong>42</strong>项功能需求</div>
</div>
'''
slides.append(('p1_cover', html))

# Slide 1-2: User Research Methods
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #e94560; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 30px 50px; flex: 1; display: flex; flex-wrap: wrap; gap: 16px; align-content: flex-start; }
.method-card { width: calc(33% - 12px); height: 110px; border-radius: 10px; padding: 16px; display: flex; flex-direction: column; }
.method-card .icon { font-size: 24px; margin-bottom: 6px; }
.method-card .name { font-size: 14px; font-weight: 700; font-family: sans-serif; margin-bottom: 4px; }
.method-card .desc { font-size: 11px; font-family: sans-serif; opacity: 0.7; line-height: 1.4; }
.c1 { background: #e8f0fe; } .c1 .name { color: #1a73e8; }
.c2 { background: #fce8e6; } .c2 .name { color: #d93025; }
.c3 { background: #e6f4ea; } .c3 .name { color: #188038; }
.c4 { background: #fef7e0; } .c4 .name { color: #f9ab00; }
.c5 { background: #f3e8fd; } .c5 .name { color: #9334e6; }
.c6 { background: #e0f7fa; } .c6 .name { color: #00acc1; }
</style>
<div class="header">
  <span class="header-num">01</span>
  <span class="header-title">用户研究方法论</span>
</div>
<div class="content">
  <div class="method-card c1"><div class="icon">&#128172;</div><div class="name">用户访谈</div><div class="desc">半结构化访谈 12 位不同专业团支书，深入了解工作流程全貌与隐性需求</div></div>
  <div class="method-card c2"><div class="icon">&#128202;</div><div class="name">问卷调查</div><div class="desc">覆盖 3 所高校 87 份有效问卷，对定性发现进行定量验证与优先级排序</div></div>
  <div class="method-card c3"><div class="icon">&#128269;</div><div class="name">竞品分析</div><div class="desc">对比智慧团建等 4 款产品，功能矩阵 + SWOT 分析，明确差异化定位</div></div>
  <div class="method-card c4"><div class="icon">&#128200;</div><div class="name">亲和力图</div><div class="desc">200+ 条原始反馈逐条聚类，归纳为 6 大类 18 子类痛点分布</div></div>
  <div class="method-card c5"><div class="icon">&#128101;</div><div class="name">用户画像</div><div class="desc">基于访谈数据构建核心人物「张同学」，具象化目标用户特征与需求</div></div>
  <div class="method-card c6"><div class="icon">&#128197;</div><div class="name">用户体验地图</div><div class="desc">以团日活动为例绘制 7 阶段旅程，识别 AI 介入点与效率提升机会</div></div>
</div>
'''
slides.append(('p1_methods', html))

# Slide 1-3: Pain Points
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #e94560; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 24px 50px; flex: 1; }
.pain-row { display: flex; align-items: center; margin-bottom: 14px; border-left: 4px solid #e94560; padding-left: 16px; }
.pain-cat { width: 130px; font-size: 13px; font-weight: 700; font-family: sans-serif; color: #1a1a2e; }
.pain-bar-wrap { flex: 1; }
.pain-bar { height: 28px; border-radius: 14px; display: flex; align-items: center; padding-left: 14px; font-size: 12px; color: #fff; font-family: sans-serif; font-weight: 600; }
.bar-100 { width: 100%; background: linear-gradient(90deg, #d93025, #e94560); }
.bar-90 { width: 90%; background: linear-gradient(90deg, #e94560, #ff6b6b); }
.bar-78 { width: 78%; background: linear-gradient(90deg, #f9ab00, #ffb300); }
.bar-70 { width: 70%; background: linear-gradient(90deg, #1a73e8, #4fc3f7); }
.bar-63 { width: 63%; background: linear-gradient(90deg, #9334e6, #ce93d8); }
.insight-box { margin-top: 18px; background: #e8f0fe; border-radius: 10px; padding: 16px 20px; border-left: 4px solid #1a73e8; }
.insight-box .label { font-size: 12px; color: #1a73e8; font-weight: 700; font-family: sans-serif; margin-bottom: 4px; }
.insight-box .text { font-size: 13px; color: #333; font-family: sans-serif; line-height: 1.5; }
</style>
<div class="header">
  <span class="header-num">02</span>
  <span class="header-title">痛点分析与关键发现</span>
</div>
<div class="content">
  <div class="pain-row">
    <div class="pain-cat">文书撰写负担</div>
    <div class="pain-bar-wrap"><div class="pain-bar bar-100">92% 团支书认为最耗时</div></div>
  </div>
  <div class="pain-row">
    <div class="pain-cat">通知沟通成本</div>
    <div class="pain-bar-wrap"><div class="pain-bar bar-78">78% 反映通知团员成本最高</div></div>
  </div>
  <div class="pain-row">
    <div class="pain-cat">工作缺乏系统化</div>
    <div class="pain-bar-wrap"><div class="pain-bar bar-70">70%+ 关键节点易遗漏</div></div>
  </div>
  <div class="pain-row">
    <div class="pain-cat">数据管理分散</div>
    <div class="pain-bar-wrap"><div class="pain-bar bar-90">90%+ 资料分散在各处</div></div>
  </div>
  <div class="pain-row">
    <div class="pain-cat">换届经验断档</div>
    <div class="pain-bar-wrap"><div class="pain-bar bar-63">63% 交接不完整导致断档</div></div>
  </div>
  <div class="insight-box">
    <div class="label">&#128270; 关键洞察</div>
    <div class="text">团支书最大的共情痛点不是「工作量大」，而是「做了大量重复性文书工作，却难以体现工作价值」。AI 辅助应将事务性工作压缩 80% 以上，释放精力到组织服务工作中。</div>
  </div>
</div>
'''
slides.append(('p1_painpoints', html))

# Slide 1-4: Requirements Matrix
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #e94560; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 20px 50px; flex: 1; }
table { width: 100%; border-collapse: collapse; font-family: sans-serif; }
th { background: #1a1a2e; color: #fff; padding: 10px 12px; font-size: 13px; text-align: left; }
td { padding: 9px 12px; font-size: 12px; border-bottom: 1px solid #e0e0e0; color: #333; }
tr:nth-child(even) td { background: #f8f9fa; }
.tag { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 11px; font-weight: 700; }
.tag-p0 { background: #fce8e6; color: #d93025; }
.tag-p1 { background: #fef7e0; color: #f9ab00; }
.tag-ai { background: #e6f4ea; color: #188038; }
.highlight { background: #fff3e0 !important; }
.highlight td { font-weight: 600; }
</style>
<div class="header">
  <span class="header-num">03</span>
  <span class="header-title">功能需求矩阵 — 7 大模块 / 42 项功能</span>
</div>
<div class="content">
  <table>
    <tr><th>模块</th><th>核心功能</th><th>优先级</th><th>AI 赋能</th></tr>
    <tr><td><b>基础团务</b></td><td>团员管理 / 团费收缴 / 组织关系转接</td><td><span class="tag tag-p0">P0</span></td><td>自动催缴提醒</td></tr>
    <tr><td><b>组织生活</b></td><td>三会两制一课 / 团日活动全流程</td><td><span class="tag tag-p0">P0</span></td><td>AI 策划生成 / AI 会议纪要</td></tr>
    <tr><td><b>思想引领</b></td><td>每日一学 / 学习打卡 / 完成率统计</td><td><span class="tag tag-p0">P0</span></td><td>AI 自动生成学习内容</td></tr>
    <tr class="highlight"><td><b>AI Agent &#9733;</b></td><td>知识库 / 智能问答 / 文档生成 / PPT 生成</td><td><span class="tag tag-p0">P0</span></td><td><span class="tag tag-ai">DeepSeek+Dify RAG</span></td></tr>
    <tr><td><b>消息通知</b></td><td>企微推送 / 阅读回执 / 群机器人</td><td><span class="tag tag-p1">P0-P1</span></td><td>自动定时推送</td></tr>
    <tr><td><b>数据分析</b></td><td>支部看板 / 趋势分析 / 数据导出</td><td><span class="tag tag-p1">P0-P2</span></td><td>AI 分析建议</td></tr>
  </table>
  <div style="margin-top:14px;display:flex;gap:20px;justify-content:center;font-size:12px;color:#666;font-family:sans-serif;">
    <span><span class="tag tag-p0">P0</span> 核心功能（已实现）</span>
    <span><span class="tag tag-p1">P0-P2</span> 优先级分层</span>
  </div>
</div>
'''
slides.append(('p1_requirements', html))

# ================================================================
# PART 2: CONCEPTUAL DESIGN SLIDES
# ================================================================

# Slide 2-1: Cover - Conceptual Design
html = '''
<style>
.slide { background: linear-gradient(135deg, #0f3460 0%, #16213e 50%, #1a1a2e 100%); }
.deco-line { position: absolute; top: 0; right: 0; width: 8px; height: 100%; background: linear-gradient(180deg, #0f3460, #e94560); }
.badge { position: absolute; top: 40px; left: 50px; background: rgba(233,69,96,0.2); border: 1px solid #e94560; color: #e94560; padding: 6px 20px; border-radius: 20px; font-size: 14px; font-family: sans-serif; }
.title-area { position: absolute; left: 80px; top: 140px; }
.title-main { font-size: 52px; font-weight: 800; color: #fff; font-family: sans-serif; letter-spacing: 2px; }
.title-sub { font-size: 22px; color: rgba(255,255,255,0.6); font-family: sans-serif; margin-top: 16px; }
.accent-line { width: 80px; height: 4px; background: #e94560; margin-top: 24px; border-radius: 2px; }
.stats-bar { position: absolute; bottom: 50px; left: 80px; right: 80px; display: flex; gap: 40px; }
.stat-item { color: rgba(255,255,255,0.5); font-size: 13px; font-family: sans-serif; }
.stat-item strong { color: #4fc3f7; font-size: 20px; display: block; }
.deco-circle { position: absolute; left: -80px; bottom: -80px; width: 400px; height: 400px; border-radius: 50%; background: radial-gradient(circle, rgba(79,195,247,0.08) 0%, transparent 70%); }
</style>
<div class="deco-line"></div>
<div class="badge">PART 02</div>
<div class="title-area">
  <div class="title-main">概念设计</div>
  <div class="title-sub">系统架构 · AI 能力 · 核心交互流程</div>
  <div class="accent-line"></div>
</div>
<div class="deco-circle"></div>
<div class="stats-bar">
  <div class="stat-item"><strong>5</strong>层系统架构</div>
  <div class="stat-item"><strong>23</strong>套专业模板</div>
  <div class="stat-item"><strong>14</strong>张核心数据表</div>
  <div class="stat-item"><strong>7</strong>大功能模块</div>
</div>
'''
slides.append(('p2_cover', html))

# Slide 2-2: Project Overall Framework (项目总体框架图 - KEY SLIDE)
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #0f3460, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #4fc3f7; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 20px 40px; flex: 1; display: flex; flex-direction: column; gap: 8px; }
.fw-row { display: flex; gap: 8px; justify-content: center; }
.layer { border-radius: 8px; padding: 10px 16px; text-align: center; font-family: sans-serif; }
.layer-wide { flex: 1; }
.l-user { background: #e3f2fd; border: 2px solid #1565c0; }
.l-user .lt { color: #1565c0; font-size: 11px; font-weight: 700; }
.l-user .lc { color: #333; font-size: 11px; margin-top: 3px; }
.l-frontend { background: #e8f5e9; border: 2px solid #2e7d32; }
.l-frontend .lt { color: #2e7d32; font-size: 11px; font-weight: 700; }
.l-frontend .lc { color: #333; font-size: 11px; margin-top: 3px; }
.l-backend { background: #fff3e0; border: 2px solid #e65100; display: flex; flex-direction: column; align-items: center; }
.l-backend .lt { color: #e65100; font-size: 11px; font-weight: 700; }
.l-backend .modules { display: flex; gap: 6px; margin-top: 4px; flex-wrap: wrap; justify-content: center; }
.l-backend .modules span { background: #fff; border: 1px solid #ffcc80; padding: 2px 10px; border-radius: 4px; font-size: 10px; color: #333; }
.l-backend .modules .ai-tag { background: #d32f2f; color: #fff; border: none; font-weight: 700; }
.l-data { background: #f3e5f5; border: 2px solid #6a1b9a; }
.l-data .lt { color: #6a1b9a; font-size: 11px; font-weight: 700; }
.l-data .lc { color: #333; font-size: 11px; margin-top: 3px; }
.l-integrate { background: #e0f7fa; border: 2px solid #00838f; }
.l-integrate .lt { color: #00838f; font-size: 11px; font-weight: 700; }
.l-integrate .lc { color: #333; font-size: 11px; margin-top: 3px; }
.arrow { text-align: center; color: #bbb; font-size: 12px; line-height: 1; }
.tag-ai-star { display: inline-block; background: #d32f2f; color: #fff; padding: 2px 8px; border-radius: 4px; font-size: 10px; font-weight: 700; margin-left: 6px; }
.framework-note { text-align: center; font-size: 11px; color: #888; font-family: sans-serif; margin-top: 4px; }
</style>
<div class="header">
  <span class="header-num">01</span>
  <span class="header-title">项目总体框架图</span>
</div>
<div class="content">
  <div class="fw-row">
    <div class="layer layer-wide l-user">
      <div class="lt">&#9660; 用户层</div>
      <div class="lc">Web 浏览器 | 企业微信内置浏览器 | 手机端</div>
    </div>
  </div>
  <div class="arrow">&#8595;</div>
  <div class="fw-row">
    <div class="layer layer-wide l-frontend">
      <div class="lt">&#9660; 表现层（前端）</div>
      <div class="lc">React 18 + TypeScript + Ant Design 5.x + Zustand | 16 个页面模块</div>
    </div>
  </div>
  <div class="arrow">&#8595; RESTful API</div>
  <div class="fw-row">
    <div class="layer layer-wide l-backend">
      <div class="lt">&#9660; 业务层（后端）— Python FastAPI + SQLAlchemy</div>
      <div class="modules">
        <span>团务管理</span><span>组织生活</span><span class="ai-tag">AI 服务 &#9733;</span>
        <span>消息通知</span><span>学习管理</span><span>数据分析</span><span>模板系统</span>
      </div>
      <div style="font-size:10px;color:#888;margin-top:4px;">15 个 API 端点模块 | 企业微信 OAuth</div>
    </div>
  </div>
  <div class="arrow">&#8595;</div>
  <div class="fw-row">
    <div class="layer layer-wide l-data">
      <div class="lt">&#9660; 数据层</div>
      <div class="lc">MySQL（14 张核心表）+ Redis（缓存） + 文件存储 + Dify AI 编排 + DeepSeek API</div>
    </div>
  </div>
  <div class="arrow">&#8595;</div>
  <div class="fw-row">
    <div class="layer layer-wide l-integrate">
      <div class="lt">&#9660; 外部集成层</div>
      <div class="lc">企业微信 API（消息推送）| OAuth 2.0 扫码登录 | 群机器人 Webhook</div>
    </div>
  </div>
  <div class="framework-note">微服务架构 | Docker 一键部署 | 可水平扩展 | 前后端完全分离</div>
</div>
'''
slides.append(('p2_framework', html))

# Slide 2-3: AI Capability Architecture
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #0f3460, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #4fc3f7; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 20px 40px; flex: 1; display: flex; flex-direction: column; gap: 6px; }
.ai-row { display: flex; gap: 10px; justify-content: center; }
.ai-card { border-radius: 10px; padding: 12px 16px; text-align: center; font-family: sans-serif; }
.ai-deepseek { background: linear-gradient(135deg,#ffebee,#fff); border: 2px solid #d32f2f; flex: 1; }
.ai-deepseek .t { color: #d32f2f; font-size: 16px; font-weight: 700; }
.ai-deepseek .d { color: #555; font-size: 11px; }
.ai-dify { background: linear-gradient(135deg,#e3f2fd,#fff); border: 2px solid #1565c0; flex: 1; }
.ai-dify .t { color: #1565c0; font-size: 14px; font-weight: 700; }
.ai-dify .tags { display: flex; gap: 6px; justify-content: center; margin-top: 4px; }
.ai-dify .tags span { background: #fff; border: 1px solid #90caf9; padding: 2px 10px; border-radius: 4px; font-size: 10px; color: #333; }
.ai-split { display: flex; gap: 10px; }
.ai-prompt { flex: 1; background: linear-gradient(135deg,#e8f5e9,#fff); border: 2px solid #2e7d32; border-radius: 10px; padding: 10px; }
.ai-prompt .t { color: #2e7d32; font-size: 12px; font-weight: 700; margin-bottom: 4px; text-align: center; }
.ai-prompt .items { font-size: 10px; color: #444; line-height: 1.8; text-align: center; }
.ai-kb { flex: 1; background: linear-gradient(135deg,#f3e5f5,#fff); border: 2px solid #6a1b9a; border-radius: 10px; padding: 10px; }
.ai-kb .t { color: #6a1b9a; font-size: 12px; font-weight: 700; margin-bottom: 4px; text-align: center; }
.ai-kb .items { font-size: 10px; color: #444; line-height: 1.8; text-align: center; }
.ai-templates { background: linear-gradient(135deg,#fff3e0,#fff); border: 2px solid #e65100; border-radius: 10px; padding: 10px; }
.ai-templates .t { color: #e65100; font-size: 12px; font-weight: 700; margin-bottom: 4px; text-align: center; }
.ai-templates .tags2 { display: flex; gap: 6px; justify-content: center; flex-wrap: wrap; }
.ai-templates .tags2 span { color: #fff; padding: 2px 8px; border-radius: 4px; font-size: 9px; }
.arrow2 { text-align: center; color: #bbb; font-size: 10px; line-height: 1; }
</style>
<div class="header">
  <span class="header-num">02</span>
  <span class="header-title">AI 能力架构</span>
</div>
<div class="content">
  <div class="ai-row"><div class="ai-card ai-deepseek"><div class="t">DeepSeek 大语言模型</div><div class="d">中文能力业界领先 | 推理成本为 GPT-4 的 1/20 | 1M Token 长上下文</div></div></div>
  <div class="arrow2">&#8595;</div>
  <div class="ai-row"><div class="ai-card ai-dify"><div class="t">Dify AI 编排平台</div><div class="tags"><span>知识库管理</span><span>RAG 检索</span><span>Prompt 模板</span><span>日志追踪</span></div></div></div>
  <div class="arrow2">&#8595;</div>
  <div class="ai-split">
    <div class="ai-prompt"><div class="t">Prompt 模板引擎</div><div class="items">新闻稿生成<br>策划方案生成<br>会议纪要生成<br>工作总结生成<br>推优意见生成<br><b>SVG PPT 生成</b></div></div>
    <div class="ai-kb"><div class="t">知识库 (RAG)</div><div class="items">团建材料<br>政策文件<br>学习资料<br>团章团规<br>活动案例<br>换届传承</div></div>
  </div>
  <div class="arrow2">&#8595;</div>
  <div class="ai-row"><div class="ai-card ai-templates"><div class="t">LayoutTemplate 模板系统 — 23 套专业布局</div>
    <div class="tags2">
      <span style="background:#d32f2f;">党政 x5</span><span style="background:#1565c0;">学术 x4</span>
      <span style="background:#00695c;">科技 x4</span><span style="background:#37474f;">商务 x4</span>
      <span style="background:#6a1b9a;">专业 x3</span><span style="background:#e65100;">特色 x3</span>
    </div>
    <div style="font-size:9px;color:#888;margin-top:4px;">设计规范注入提示词 — AI 严格遵循配色/字体/布局</div>
  </div></div>
</div>
'''
slides.append(('p2_ai_arch', html))

# Slide 2-4: AI PPT Generation Flow
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #0f3460, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #4fc3f7; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 16px 40px; flex: 1; display: flex; flex-direction: column; gap: 4px; align-items: center; }
.flow-step { border-radius: 8px; padding: 8px 20px; text-align: center; font-family: sans-serif; width: 70%; }
.fs-input { background: #ffebee; border: 2px solid #d32f2f; }
.fs-input .t { color: #d32f2f; font-size: 13px; font-weight: 700; }
.fs-input .d { color: #555; font-size: 11px; }
.fs-options { display: flex; gap: 8px; justify-content: center; width: 85%; }
.fs-opt { flex: 1; background: #e3f2fd; border: 2px solid #1565c0; border-radius: 8px; padding: 6px; text-align: center; font-family: sans-serif; }
.fs-opt .t { color: #1565c0; font-size: 11px; font-weight: 700; }
.fs-opt .d { color: #555; font-size: 10px; }
.fs-core { background: #e8f5e9; border: 2px solid #2e7d32; border-radius: 8px; padding: 8px 20px; text-align: left; font-family: sans-serif; width: 90%; }
.fs-core .t { color: #2e7d32; font-size: 12px; font-weight: 700; text-align: center; margin-bottom: 4px; }
.fs-core .steps { font-size: 10px; color: #333; line-height: 1.7; }
.fs-output { background: #f3e5f5; border: 2px solid #6a1b9a; border-radius: 8px; padding: 8px 24px; text-align: center; font-family: sans-serif; width: 60%; }
.fs-output .t { color: #6a1b9a; font-size: 14px; font-weight: 700; }
.fs-output .d { color: #555; font-size: 10px; }
.arr { text-align: center; color: #bbb; font-size: 12px; line-height: 1; }
.stats { display: flex; gap: 20px; justify-content: center; font-size: 10px; color: #888; font-family: sans-serif; margin-top: 4px; }
</style>
<div class="header">
  <span class="header-num">03</span>
  <span class="header-title">AI PPT 生成流程 — 核心创新</span>
</div>
<div class="content">
  <div class="flow-step fs-input"><div class="t">&#9654; 用户输入</div><div class="d">主题 + 要求 + 页数</div></div>
  <div class="arr">&#8595;</div>
  <div class="fs-options">
    <div class="fs-opt"><div class="t">&#128203; 选择布局模板</div><div class="d">23 套 / 6 类别</div></div>
    <div class="fs-opt"><div class="t">&#128247; 叠加学校 Logo</div><div class="d">自动透明背景</div></div>
    <div class="fs-opt"><div class="t">&#128218; 知识库材料</div><div class="d">上传-学习-生成</div></div>
  </div>
  <div class="arr">&#8595;</div>
  <div class="fs-core">
    <div class="t">&#9889; AI 直接生成 — 跳过大纲预览，一步到位</div>
    <div class="steps">
      1. 模板设计规范注入提示词（配色/字体/布局约束）<br>
      2. DeepSeek + Dify 生成 SVG 页面（5-10 页）<br>
      3. SVG 后处理（图标嵌入 / 路径优化 / 结构验证）<br>
      4. python-pptx 构建可编辑 PPTX 文件<br>
      5. 可选：Logo 叠加（每页右上角 150px 透明叠加）
    </div>
  </div>
  <div class="arr">&#8595;</div>
  <div class="fs-output"><div class="t">&#128230; 返回可下载 PPTX</div><div class="d">标准 .pptx | Office/WPS 直接编辑 | 文字与布局完整保留</div></div>
  <div class="stats">
    <span>&#9200; 生成 60-120 秒</span>
    <span>&#128203; 23 套模板</span>
    <span>&#9998;&#65039; 可直接编辑</span>
    <span>&#128274; Logo 叠加</span>
  </div>
</div>
'''
slides.append(('p2_ppt_flow', html))

# Slide 2-5: Information Architecture
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #0f3460, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #4fc3f7; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 20px 40px; flex: 1; display: flex; flex-wrap: wrap; gap: 12px; justify-content: center; align-content: flex-start; }
.ia-card { width: calc(33% - 10px); border-radius: 10px; padding: 14px; border: 2px solid; font-family: sans-serif; }
.ia-card .t { font-size: 14px; font-weight: 700; margin-bottom: 6px; }
.ia-card .d { font-size: 11px; line-height: 1.5; color: #555; }
.ia-card .items { font-size: 10px; color: #666; margin-top: 4px; }
.ia-c1 { background: #fff5f5; border-color: #d32f2f; } .ia-c1 .t { color: #d32f2f; }
.ia-c2 { background: #e3f2fd; border-color: #1565c0; } .ia-c2 .t { color: #1565c0; }
.ia-c3 { background: #e8f5e9; border-color: #2e7d32; } .ia-c3 .t { color: #2e7d32; }
.ia-c4 { background: #fff3e0; border-color: #e65100; } .ia-c4 .t { color: #e65100; }
.ia-c5 { background: #f3e5f5; border-color: #6a1b9a; } .ia-c5 .t { color: #6a1b9a; }
.ia-c6 { background: #e0f7fa; border-color: #00838f; } .ia-c6 .t { color: #00838f; }
.ia-star { background: #ffebee; border-color: #d32f2f; border-width: 3px; }
.ia-star .t { color: #d32f2f; }
</style>
<div class="header">
  <span class="header-num">04</span>
  <span class="header-title">信息架构 — 7 大模块 / 22 个二级页面</span>
</div>
<div class="content">
  <div class="ia-card ia-c1"><div class="t">&#128202; 工作台</div><div class="d">支部健康度评分</div><div class="items">待办聚合 / 数据概览 / 智能预警</div></div>
  <div class="ia-card ia-c2"><div class="t">&#128101; 团务管理</div><div class="d">团员 / 团费 / 组织 / 推优</div><div class="items">信息管理 / 批量导入 / 线上转接 / 全流程跟踪</div></div>
  <div class="ia-card ia-c3"><div class="t">&#128197; 组织生活</div><div class="d">三会两制一课 + 团日活动</div><div class="items">5 种会议 / 签到 / AI 纪要 / 全流程管理</div></div>
  <div class="ia-card ia-c4 ia-star"><div class="t">&#9889; AI Agent &#9733;</div><div class="d">知识库 / 问答 / 文档 / PPT</div><div class="items">RAG 检索 / 5 类文档生成 / 23 套模板 / Logo 叠加</div></div>
  <div class="ia-card ia-c5"><div class="t">&#128214; 每日一学</div><div class="d">AI 生成 + 企微推送</div><div class="items">打卡统计 / 完成率 / 未完成提醒</div></div>
  <div class="ia-card ia-c6"><div class="t">&#128276; 消息通知</div><div class="d">企微直达 + 阅读回执</div><div class="items">模板管理 / 群机器人 / 触达率分析</div></div>
  <div style="width:100%;text-align:center;font-size:11px;color:#888;font-family:sans-serif;margin-top:4px;">卡片分类法对 42 项功能归类 | 22 个二级页面覆盖团支书全流程工作</div>
</div>
'''
slides.append(('p2_ia', html))

# Slide 2-6: Benefits Comparison
html = '''
<style>
.slide { background: #fff; }
.header { height: 100px; background: linear-gradient(135deg, #0f3460, #16213e); padding: 0 50px; display: flex; align-items: center; }
.header-num { color: #4fc3f7; font-size: 14px; font-weight: 700; font-family: sans-serif; margin-right: 16px; }
.header-title { color: #fff; font-size: 22px; font-weight: 700; font-family: sans-serif; }
.content { padding: 20px 40px; flex: 1; }
table { width: 100%; border-collapse: collapse; font-family: sans-serif; }
th { background: #0f3460; color: #fff; padding: 10px 12px; font-size: 12px; text-align: left; }
td { padding: 8px 12px; font-size: 12px; border-bottom: 1px solid #e0e0e0; color: #333; }
tr:nth-child(even) td { background: #f8f9fa; }
.num-highlight { color: #d32f2f; font-weight: 700; font-size: 16px; }
.num-green { color: #2e7d32; font-weight: 700; }
</style>
<div class="header">
  <span class="header-num">05</span>
  <span class="header-title">核心创新点与效益预测</span>
</div>
<div class="content">
  <table>
    <tr><th style="width:25%;">创新点</th><th style="width:35%;">技术内涵</th><th style="width:40%;">差异化价值</th></tr>
    <tr><td><b>AI 全流程赋能</b></td><td>DeepSeek 驱动 42 项功能</td><td>传统团务系统无 AI 能力</td></tr>
    <tr><td><b>知识库 + Agent</b></td><td>RAG 技术 + 经验数字化</td><td>解决换届断档问题</td></tr>
    <tr><td><b>PPT 模板系统</b></td><td>23 套设计规范注入提示词</td><td>专业级输出，非通用 AI 可比</td></tr>
    <tr><td><b>企微深度集成</b></td><td>消息推送 + OAuth + 工作台</td><td>100% 触达率，零学习成本</td></tr>
  </table>
  <div style="margin-top:16px;">
    <table>
      <tr><th style="width:28%;">指标</th><th style="width:24%;">传统模式</th><th style="width:24%;">AI 模式</th><th style="width:24%;">提升</th></tr>
      <tr><td><b>新闻稿撰写</b></td><td>30 分钟/篇</td><td class="num-green">10 秒</td><td class="num-highlight">180x</td></tr>
      <tr><td><b>活动策划</b></td><td>2 小时</td><td class="num-green">10 分钟</td><td class="num-highlight">12x</td></tr>
      <tr><td><b>会议纪要</b></td><td>30 分钟</td><td class="num-green">即时</td><td class="num-highlight">&#8734;</td></tr>
      <tr><td><b>通知触达率</b></td><td>~60%（微信群）</td><td class="num-green">95%+（企微）</td><td class="num-highlight">1.6x</td></tr>
    </table>
  </div>
  <div style="margin-top:10px;text-align:center;font-size:11px;color:#888;font-family:sans-serif;">日均节省团支书 2-3 小时 | 年均每个支部节省 500+ 小时</div>
</div>
'''
slides.append(('p2_benefits', html))


# ================================================================
# GENERATE ALL SLIDES
# ================================================================
def main():
    print('=' * 50)
    print('Generating PPT-style slide images')
    print('=' * 50)
    for name, html in slides:
        gen_png(name, html)
    print('=' * 50)
    print(f'Generated in: {OUTPUT_DIR}')
    print('Files:')
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith('.png'):
            fp = os.path.join(OUTPUT_DIR, f)
            print(f'  {f}  ({os.path.getsize(fp)//1024} KB)')


if __name__ == '__main__':
    main()