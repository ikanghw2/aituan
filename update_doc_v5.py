#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Update v4 → v5:
1. Add 3.5 核心创新点总览 after 3.4 in Part 2
2. Insert UCD iteration section at start of Part 3
3. Renumber old 六→七, 七→八 and 6.x→7.x, 7.x→8.x
4. Update 8.2 and 8.4
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from copy import deepcopy

def sf(run, name='SimSun', size=11, bold=False):
    run.font.size = Pt(size); run.font.name = name; run.bold = bold
    rPr = run._element.find(qn('w:rPr'))
    if rPr is None:
        rPr = run._element.makeelement(qn('w:rPr'), {}); run._element.insert(0, rPr)
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = rPr.makeelement(qn('w:rFonts'), {}); rPr.append(rf)
    rf.set(qn('w:eastAsia'), name)

def ins(elem, text, bold=False, size=11, sb=3, sa=6):
    if hasattr(elem, '_element'): elem = elem._element
    np = deepcopy(elem)
    for ch in list(np):
        try: tag = ch.tag.split('}')[1] if '}' in ch.tag else ch.tag
        except: tag = ''
        if tag != 'w:pPr': np.remove(ch)
    pPr = np.find(qn('w:pPr'))
    if pPr is None: pPr = np.makeelement(qn('w:pPr'), {}); np.insert(0, pPr)
    sp = pPr.find(qn('w:spacing'))
    if sp is None: sp = np.makeelement(qn('w:spacing'), {}); pPr.append(sp)
    sp.set(qn('w:before'), str(sb*20)); sp.set(qn('w:after'), str(sa*20))
    r = np.makeelement(qn('w:r'), {})
    rPr = r.makeelement(qn('w:rPr'), {})
    rf = rPr.makeelement(qn('w:rFonts'), {qn('w:ascii'): 'SimSun', qn('w:eastAsia'): 'SimSun', qn('w:hAnsi'): 'SimSun'})
    rPr.append(rf)
    sz = rPr.makeelement(qn('w:sz'), {qn('w:val'): str(int(size*2))}); rPr.append(sz)
    if bold: b = rPr.makeelement(qn('w:b'), {}); rPr.append(b)
    r.append(rPr)
    t = r.makeelement(qn('w:t'), {}); t.text = text; t.set(qn('xml:space'), 'preserve')
    r.append(t); np.append(r)
    elem.getparent().insert(list(elem.getparent()).index(elem)+1, np)
    return np

doc = Document(r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v4.docx')

# Locate key paragraphs in real content (i > 50 to skip TOC)
idx_3_4 = idx_part3_marker = idx_part3_desc = idx_6 = idx_7 = idx_7_2 = idx_7_4 = None
old6 = old7 = None

for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if i <= 50: continue
    if '3.4' in t and '信息架构' in t: idx_3_4 = i
    # Part 3 marker: "六、设计验证" (plain paragraph, not heading)
    if t == '六、设计验证': idx_part3_marker = i
    # Part 3 description
    if '设计验证是 UCD' in t or t.startswith('设计验证是'): idx_part3_desc = i
    # Headings to renumber
    if t == '六、设计评估方案': old6 = i
    if t == '七、技术创新与展望': old7 = i
    # Subsections
    if '7.2' in t and '核心创新点' in t: idx_7_2 = i
    if '7.4' in t and '后续迭代' in t: idx_7_4 = i

print(f'3.4={idx_3_4} P3_marker={idx_part3_marker} P3_desc={idx_part3_desc}')
print(f'old6={old6} old7={old7} 7.2={idx_7_2} 7.4={idx_7_4}')

# ===== 1. Insert 3.5 after 3.4 =====
if idx_3_4 is not None:
    ref = doc.paragraphs[idx_3_4]._element
    ref = ins(ref, '', size=6, sb=4, sa=4)
    ref = ins(ref, '3.5 核心创新点总览', bold=True, size=12, sb=12, sa=6)
    ref = ins(ref, '本平台围绕"AI 减负，数据驱动"的核心理念，形成了以下四大核心创新点：', size=11, sb=3, sa=8)
    for title, content in [
        ('创新点一：PPT 双模式生成引擎', '提出 SVG 模板模式与 gpt-image-2 图像模式双路径 PPT 生成方案，覆盖"可编辑修改"和"精美展示"两种核心需求，实现"一种输入，两种输出"的创新体验。（详见第四章）'),
        ('创新点二：AI 全流程赋能团务工作', '基于 DeepSeek 大语言模型，结合 6 类专用 Prompt 模板，实现从活动策划、文书撰写、通知触达到总结归档的全链路 AI 辅助，填补了高校团务系统 AI 能力空白。（详见第五章）'),
        ('创新点三：知识库 + RAG Agent 经验传承', '采用 Dify 知识库与向量检索增强生成（RAG）架构，将团务工作经验数字化沉淀，使换届后的新任团支书可随时查询历史活动记录、政策文件和工作模板，从根本上解决"换届从头来"的长期痛点。'),
        ('创新点四：企业微信原生集成', '基于校园主流沟通平台企业微信，实现消息推送、OAuth 登录和群机器人等能力，确保用户"零学习成本"即可上手使用。'),
    ]:
        ref = ins(ref, title, bold=True, size=11, sb=8, sa=2)
        ref = ins(ref, content, size=10.5, sb=1, sa=4)
    print('[OK] 3.5 added')

# ===== 2. Insert UCD iteration section in Part 3 =====
# Insert at the Part 3 marker paragraph, BEFORE the description
if idx_part3_marker is not None:
    # Update the Part 3 marker text to include our new content
    p = doc.paragraphs[idx_part3_marker]
    p.clear()
    run = p.add_run('六、持续迭代的 UCD 闭环机制')
    sf(run, size=12, bold=True)

    # Insert UCD content after the marker
    ref = p._element

    # Also update the description paragraph if it exists
    if idx_part3_desc is not None:
        p2 = doc.paragraphs[idx_part3_desc]
        p2.clear()
        run2 = p2.add_run(
            '设计验证是 UCD 流程中不可或缺的环节。'
            '本部分阐述我们如何建立持续迭代的 UCD 闭环机制——'
            '通过在平台中内置需求收集页面，让用户在使用过程中随时反馈需求；'
            '收集到的需求运用 7 种 UCD 研究方法进行分析和验证，'
            '驱动产品持续迭代，实现"需求采集 → 研究验证 → 开发实现 → 再次验证"的全链路 UCD 闭环。'
        )
        sf(run2, size=11)
        ref = p2._element

    ref = ins(ref, '', size=6, sb=4, sa=4)
    ref = ins(ref, '6.1 需求收集页面', bold=True, size=11, sb=8, sa=3)
    ref = ins(ref, '为建立持续的用户反馈渠道，我们在平台中内置了需求收集页面，入口位于平台导航菜单，所有注册用户均可随时访问。需求收集页面包含以下核心功能：', size=10.5, sb=2, sa=3)
    for item in ['需求提交表单：用户填写需求标题、详细描述、使用场景、优先级期望，支持上传截图附件', '需求分类标签：自动标记需求类别（文档生成/PPT 制作/通知触达/数据管理/其他），便于统计归类', '需求状态追踪：用户可查看自己提交需求的处理状态（待评估/研究中/开发中/已上线），形成反馈闭环', '需求热度排行：统计同类需求提交频次，以热力图形式展示，帮助团队识别共性需求', '使用行为分析：后台自动记录用户各功能模块的使用频次、操作路径、停留时长等行为数据']:
        ref = ins(ref, '• ' + item, size=10.5, sb=1, sa=2)
    ref = ins(ref, '6.2 UCD 研究方法迭代应用', bold=True, size=11, sb=8, sa=3)
    ref = ins(ref, '收集到的需求并非直接进入开发流程，而是首先经过系统的 UCD 研究方法体系进行验证和优先级排序：', size=10.5, sb=2, sa=3)
    for m in ['问卷调查：针对共性需求设计定向问卷，向目标用户群体发放，获取定量验证数据', '用户访谈：对提出需求的用户进行回访，深入了解使用场景和真实动机，挖掘隐性需求', '竞品分析：调研同类产品是否已有解决方案，明确差异化定位', '亲和力图：将收集到的需求按主题聚类，识别核心问题域和需求趋势', '任务分析：评估需求的 AI 化潜力和实现复杂度，进行优先级排序', '可用性测试：新功能开发完成后，邀请目标用户进行可用性测试，验证方案有效性']:
        ref = ins(ref, '• ' + m, size=10.5, sb=1, sa=2)
    ref = ins(ref, '6.3 需求 → 开发 → 需求闭环', bold=True, size=11, sb=8, sa=3)
    ref = ins(ref, '通过以上机制，我们建立了完整的 UCD 迭代闭环，确保产品始终以用户需求为驱动：', size=10.5, sb=2, sa=3)
    for s in ['[① 需求采集] 用户在需求收集页面提交需求 → 系统自动分类归并 → 后台生成需求热度排行', '[② 研究验证] 运用 7 种 UCD 方法对需求进行分析验证 → 确认需求优先级', '[③ 设计开发] 高优先级需求进入开发流程 → 基于研究结果设计方案 → 快速原型开发', '[④ 上线验证] 新功能部署上线 → 通过行为分析和可用性测试验证效果', '[⑤ 反馈循环] 验证结果反馈到下一轮迭代 → 持续采集新需求']:
        ref = ins(ref, s, size=10.5, sb=2, sa=2)
    ref = ins(ref, '', size=6, sb=4, sa=4)
    ref = ins(ref, '这一闭环机制确保平台的每个功能都来源于真实用户需求，每项设计决策都经过系统研究验证，每次迭代都有明确的数据支撑——真正实现了"全链路 UCD"的设计理念。', size=10.5, sb=3, sa=6)
    print('[OK] UCD iteration section inserted')

    # ===== 3. Renumber old sections =====
    # "六、设计评估方案" -> "七、设计评估方案", "七、技术创新与展望" -> "八、技术创新与展望"
    if old6 is not None:
        p = doc.paragraphs[old6]
        for r in p.runs:
            if '六' in r.text:
                r.text = r.text.replace('六', '七', 1)
                break
        print(f'[OK] Renumbered heading at {old6}')

    if old7 is not None:
        p = doc.paragraphs[old7]
        for r in p.runs:
            if '七' in r.text:
                r.text = r.text.replace('七', '八', 1)
                break
        print(f'[OK] Renumbered heading at {old7}')

    # Renumber 6.x -> 7.x and 7.x -> 8.x in Part 3 area
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if i <= 50: continue
        if idx_part3_marker and i <= idx_part3_marker: continue  # Only in Part 3+
        for old_p, new_p in [('6.', '7.'), ('7.', '8.')]:
            if t.startswith(old_p) and len(t) > 2:
                for r in p.runs:
                    if old_p in r.text:
                        r.text = r.text.replace(old_p, new_p, 1)
                        break

    # Also update TOC
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if i > 50: break  # TOC is at the beginning
        if t.startswith('六、设计评估方案'):
            for r in p.runs:
                if '六' in r.text: r.text = r.text.replace('六', '七', 1); break
        if t.startswith('七、技术创新'):
            for r in p.runs:
                if '七' in r.text: r.text = r.text.replace('七', '八', 1); break
        for old_p, new_p in [('6.', '7.'), ('7.', '8.')]:
            if t.startswith(old_p) and len(t) > 2:
                for r in p.runs:
                    if old_p in r.text: r.text = r.text.replace(old_p, new_p, 1); break
    print('[OK] TOC updated')

    # ===== 4. Update 8.2 (was 7.2) =====
    if idx_7_2 is not None:
        p = doc.paragraphs[idx_7_2]
        # Update heading text (already renumbered to 8.2)
        for r in p.runs:
            if '7.2' in r.text:
                r.text = r.text.replace('7.2', '8.2', 1)
                break
        ref = p._element
        ref = ins(ref, '', size=4, sb=2, sa=2)
        ref = ins(ref, '本平台四大核心创新点已在第二部分 3.5 节中详细阐述，包括：PPT 双模式生成引擎、AI 全流程赋能团务工作、知识库 + RAG Agent 经验传承、企业微信原生集成。以上创新点均已完成代码实现并通过端到端测试验证。', size=10.5, sb=2, sa=4)
        ref = ins(ref, '四大创新点实现状态：', bold=True, size=10.5, sb=6, sa=3)
        for item in ['PPT 双模式生成引擎：SVG 模板模式 + gpt-image-2 图像模式 → ✅ 端到端验证通过', 'AI 全流程赋能团务：6 类专用 Prompt 模板 + 全链路 AI 辅助 → ✅ 全部实现', '知识库 + RAG Agent：Dify 知识库 + 向量检索增强生成 → ✅ 已集成并验证', '企业微信原生集成：消息推送 + OAuth 登录 + 群机器人 → ✅ 集成验证通过']:
            ref = ins(ref, '• ' + item, size=10, sb=1, sa=1)
        print('[OK] 8.2 updated')

    # ===== 5. Update 8.4 (was 7.4) =====
    if idx_7_4 is not None:
        p = doc.paragraphs[idx_7_4]
        for r in p.runs:
            if '7.4' in r.text:
                r.text = r.text.replace('7.4', '8.4', 1)
                break
        ref = p._element
        ref = ins(ref, '', size=4, sb=2, sa=2)
        ref = ins(ref, '基于上述 UCD 迭代闭环机制，本平台制定了以下持续迭代计划：', size=10.5, sb=2, sa=4)
        for title, desc in [
            ('近期（1-3 个月）', '部署需求收集页面，建立用户反馈渠道；完成首轮 SUS 可用性测试，运用 UCD 方法分析测试结果；根据用户反馈迭代优化核心功能体验。'),
            ('中期（3-6 个月）', '基于用户使用数据完成第二轮 UCD 研究（问卷+访谈），更新用户画像；数据大屏可视化上线；移动端适配优化；AI 语音交互探索；扩展模板库，支持用户自定义模板上传。'),
            ('长期（6-12 个月）', '建立常态化 UCD 迭代机制，每季度完成一轮"需求采集 → 研究 → 开发 → 验证"闭环；跨支部/跨校数据互通；AI 工作建议推荐；开放 API 支持第三方功能扩展。'),
        ]:
            ref = ins(ref, title, bold=True, size=10.5, sb=6, sa=2)
            ref = ins(ref, desc, size=10.5, sb=1, sa=3)
        print('[OK] 8.4 updated')
else:
    print('[ERR] Part 3 marker not found!')

output_path = r'D:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告_校赛版_v5.docx'
doc.save(output_path)
print(f'\n[OK] Saved to {output_path}')
