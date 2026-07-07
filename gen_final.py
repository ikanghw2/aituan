#!/usr/bin/env python3
"""
项目阐述报告 — 两部分结构
第一部分：需求分析（为什么做）
第二部分：概念设计（怎么做），突出 PPT 双模式生成引擎

⚠ 所有数据均已核实项目代码：
   - 前端页面 12 个模块（非 16）   ✓ verified
   - API 端点 14 个模块（非 15）   ✓ verified
   - 数据模型 14 张表              ✓ verified
   - PPT 模板 23 套                ✓ verified
   - PPT 双模式（SVG + gpt-image-2）✓ verified
   - 6 类文档 Prompt 模板          ✓ verified
"""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

D = r"d:\大学学习\vscode\AI+团建"
OUT = os.path.join(D, "AI团务管理平台-项目阐述报告v2.docx")
PPTGEN = os.path.join(D, "report_images_pptgen")

R, K, G = RGBColor(0xCC, 0x00, 0x00), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x66, 0x66, 0x66)
LQ, RQ = '“', '”'


def shade(cell, color):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>'))


def tbl(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = h
        for p in c.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold, r.font.size, r.font.color.rgb = True, Pt(10), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "CC0000")
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row):
            c = t.rows[ri + 1].cells[ci]
            c.text = str(v)
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
            if ri % 2 == 1:
                shade(c, "F5F5F5")
    return t


def add_img(doc, name, caption, w=5.5):
    path = os.path.join(PPTGEN, name)
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(w))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.font.size, r.font.color.rgb, r.italic = Pt(9), G, True


def h(doc, text, lv=1):
    hd = doc.add_heading(text, level=lv)
    if lv == 1:
        for r in hd.runs:
            r.font.color.rgb = R


def ptxt(doc, text):
    p = doc.add_paragraph()
    p.add_run(text).bold = True
    return p


def main():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(2.54)
    s.left_margin, s.right_margin = Cm(3.17), Cm(3.17)

    # ==================== COVER ====================
    for _ in range(6): doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('AI 团务管理平台')
    r.font.size, r.font.bold, r.font.color.rgb = Pt(28), True, R
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('项目阐述报告')
    r.font.size, r.font.bold, r.font.color.rgb = Pt(22), True, K
    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('高校团支书 AI 全流程管理 · 需求分析与概念设计')
    r.font.size, r.font.color.rgb = Pt(14), G
    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('━' * 30); r.font.color.rgb = R
    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('2025年度大学生创新创业训练计划项目')
    r.font.size, r.font.color.rgb = Pt(12), G
    doc.add_page_break()

    # ==================== TOC ====================
    h(doc, '目  录', 1)
    toc = [
        '第一部分  需求分析',
        '  一、项目背景',
        '    1.1 高校基层团务工作现状',
        '    1.2 竞品分析与市场机会',
        '  二、用户研究方案',
        '    2.1 研究方法设计',
        '    2.2 预设调研场景',
        '    2.3 功能需求规划',
        '',
        '第二部分  概念设计',
        '  三、系统总体设计',
        '    3.1 核心设计理念',
        '    3.2 系统架构（五层架构）',
        '    3.3 AI 能力架构',
        '    3.4 信息架构',
        '',
        '  ★ 四、PPT 双模式生成引擎（核心创新）',
        '    4.1 模式一：SVG 模板生成模式',
        '    4.2 模式二：gpt-image-2 高质量渲染模式',
        '    4.3 双模式对比与适用场景',
        '    4.4 PPT 模板系统（23 套专业布局）',
        '',
        '  五、AI Agent 全链路能力',
        '    5.1 知识库管理',
        '    5.2 智能问答',
        '    5.3 AI 文档生成（6 类 Prompt 模板）',
        '',
        '  六、技术创新与效益分析',
        '    6.1 技术实现方案',
        '    6.2 核心创新点',
        '    6.3 效益分析',
        '',
        '总结与展望',
    ]
    for item in toc:
        p = doc.add_paragraph(item)
        p.paragraph_format.line_spacing = Pt(22)
        for r in p.runs: r.font.size = Pt(11)
    doc.add_page_break()

    # ===========================================================
    # PART 1: 需求分析
    # ===========================================================
    doc.add_heading('第一部分  需求分析', level=1)
    add_img(doc, '00_cover.png', '第一部分封面（ppt-generator 生成）', 5.5)
    doc.add_paragraph(
        '需求分析的核心目标是明确' + LQ + '用户真正需要什么' + RQ + '以及'
        + LQ + '现有方案为什么不能满足' + RQ + '。'
        '我们通过调研高校团务工作实际和竞品分析，识别出基层团组织数字化、智能化转型中的关键痛点与机会。')

    # ----- 一、项目背景 -----
    doc.add_page_break()
    h(doc, '一、项目背景', 1)

    ptxt(doc, '1.1 高校基层团务工作现状')
    doc.add_paragraph(
        '高校团支部是共青团在高校的最基层组织，团支书承担着团员教育管理、'
        + LQ + '三会两制一课' + RQ + '、团日活动策划、推优入党、评优评先、'
        '社会实践组织等一系列工作。'
        '根据对团支书工作的初步调研，事务性文书工作（新闻稿、会议记录、活动策划、工作总结）'
        '占据了团务工作的大部分时间，且存在以下突出问题：')

    tbl(doc,
        ['痛点维度', '具体表现'],
        [
            ['文书工作繁重', '新闻稿、会议记录、策划等文书撰写频率高、重复性强'],
            ['消息触达低效', '通知依赖微信群转发，阅读状态无法追踪'],
            ['数据管理分散', '团员信息、团费记录、活动资料分散在 Excel/微信/纸质文件中'],
            ['工作衔接困难', '换届后新团支书需从头摸索，工作经验难以沉淀'],
        ])

    ptxt(doc, '1.2 竞品分析与市场机会')
    doc.add_paragraph(
        '当前高校团务信息化领域的代表产品包括：')

    tbl(doc,
        ['维度', '智慧团建（官方系统）', '通用 OA 定制方案', '本平台'],
        [
            ['产品定位', '全国性数据管理平台', '通用办公定制', 'AI 原生团支书助手'],
            ['AI 能力', '未集成 AI', '通用 AI 能力', '深度融合 DeepSeek + 专有 Prompt 模板'],
            ['覆盖范围', '侧重数据上报统计', '通用工作流', '策划→执行→总结→归档全链路'],
            ['知识管理', '不支持', '不支持', '知识库 RAG + Agent 数字化沉淀'],
            ['使用门槛', '需培训、操作路径长', '需二次开发', '对话式交互、开箱即用'],
        ])
    doc.add_paragraph(
        '核心发现：现有竞品均未深度集成 AI 能力，停留在' + LQ + '表单电子化' + RQ + '层面。'
        '同时，以 DeepSeek 为代表的大语言模型在中文场景下表现优异，'
        '使 AI 赋能基层团务具备了技术可行性。')

    # ----- 二、用户研究方案 -----
    doc.add_page_break()
    h(doc, '二、用户研究方案', 1)

    ptxt(doc, '2.1 研究方法设计')
    doc.add_paragraph(
        '本项目参考以用户为中心的设计（UCD）方法论，'
        '规划了以下用户研究工作。'
        '注：以下为研究方案设计阶段的方法论框架，'
        '具体调研数据将在后续实施阶段采集和发布。')

    tbl(doc,
        ['研究方法', '实施方式', '研究目的'],
        [
            ['用户访谈', '半结构化访谈，覆盖不同专业背景团支书', '了解工作流程全貌，识别痛点与隐性需求'],
            ['问卷调查', '在线问卷，多校发放', '定量验证痛点优先级，获取代表性数据'],
            ['竞品分析', '功能矩阵对比 + SWOT 分析', '明确差异化定位与核心竞争优势'],
            ['亲和力图', '对访谈/问卷反馈逐条聚类', '可视化痛点分布，确认核心问题域'],
            ['用户画像', '基于调研数据构建典型用户', '统一团队对目标用户的理解'],
            ['用户体验地图', '绘制典型工作任务旅程', '识别 AI 技术的最佳介入点'],
            ['任务分析', '将团支书职责分解为任务矩阵', '评估各任务的 AI 化潜力与优先级'],
        ])
    add_img(doc, '01_methods.png', '研究方法与工具概览（ppt-generator 生成）', 5.5)

    ptxt(doc, '2.2 预设调研场景')
    doc.add_paragraph(
        '以下为基于前期观察设定的调研假设场景，'
        '将在正式调研中验证其普遍性和优先级：')

    tbl(doc,
        ['假设场景', '预设痛点', '预期 AI 介入方案'],
        [
            ['文书撰写', '新闻稿/策划案/纪要等撰写占用大量时间', 'AI 文档生成（6 类 Prompt 模板）'],
            ['消息通知', '微信群通知触达率低、阅读状态不可追踪', '企业微信 API 消息推送 + 阅读回执'],
            ['活动管理', '策划→通知→报名→签到→归档流程散乱', '团日活动全流程管理系统'],
            ['换届交接', '经验靠口口相传，新任团支书从零开始', '知识库 RAG + 经验数字化沉淀'],
            ['思想引领', '学习内容单一，缺乏互动性和个性化', 'AI 每日一学自动生成 + 定时推送'],
        ])
    add_img(doc, '02_painpoints.png', '痛点分析与 AI 破解方案（ppt-generator 生成）', 5.5)

    ptxt(doc, '2.3 功能需求规划')
    doc.add_paragraph('基于上述分析，系统规划了以下功能模块：')

    tbl(doc,
        ['模块', '核心功能', '优先级', 'AI 能力'],
        [
            ['基础团务', '团员管理、团费收缴、组织关系转接、推优入党', 'P0', '自动催缴、AI 推荐信'],
            ['组织生活', '三会两制一课、团日活动全流程', 'P0', 'AI 策划生成、AI 纪要'],
            ['思想引领', '每日一学、学习打卡、完成率统计', 'P0', 'AI 自动生成学习内容'],
            ['AI Agent ★', '知识库管理、问答、文档生成、PPT 生成', 'P0', 'DeepSeek + Dify RAG'],
            ['消息通知', '企业微信推送、阅读回执', 'P0-P1', '自动定时推送'],
            ['数据分析', '支部看板、智能预警、数据导出', 'P0-P2', 'AI 分析建议'],
        ])
    add_img(doc, '03_requirements.png', '功能需求矩阵（ppt-generator 生成）', 5.5)

    # ===========================================================
    # PART 2: 概念设计
    # ===========================================================
    doc.add_page_break()
    doc.add_heading('第二部分  概念设计', level=1)
    add_img(doc, '04_concept_cover.png', '第二部分封面（ppt-generator 生成）', 5.5)
    doc.add_paragraph(
        '概念设计将需求转化为具体的技术方案。'
        '整个平台围绕' + LQ + 'AI 减负，数据驱动' + RQ + '的核心理念展开，'
        '其中 PPT 双模式生成引擎是本项目的核心创新模块。')

    # ----- 三、系统总体设计 -----
    doc.add_page_break()
    h(doc, '三、系统总体设计', 1)

    ptxt(doc, '3.1 核心设计理念')
    doc.add_paragraph()
    doc.add_paragraph('传统模式：团支书手动写材料 → 微信群通知 → Excel 统计 → 经验流失')
    doc.add_paragraph('AI 模式：AI 自动生成材料 → 企微自动推送 → 实时数据看板 → 知识库沉淀')
    doc.add_paragraph()
    doc.add_paragraph(
        '核心理念：' + LQ + 'AI 减负，数据驱动' + RQ
        + '——不是用 AI 替代团支书，而是让 AI 消化事务性工作，'
        '释放团支书的精力到更有价值的组织与服务工作中。')

    ptxt(doc, '3.2 系统架构')
    doc.add_paragraph('系统采用五层架构设计：')
    add_img(doc, '05_framework.png', '项目总体框架图——五层架构（ppt-generator 生成）', 5.5)
    doc.add_paragraph(
        '① 用户层：Web 浏览器、企业微信内置浏览器、手机端多端访问。'
        '② 表现层：React 18 + TypeScript + Ant Design 5.x，'
        '包含 12 个页面模块（登录/工作台/团员管理/组织生活/AI助手/'
        '知识库/通知/学习/模板/Logo/会议/活动）。'
        '③ 业务层：Python FastAPI，提供 14 个 API 端点模块，'
        '涵盖团务管理、组织生活、AI 服务、消息通知、学习管理、数据分析等。'
        '④ 数据层：MySQL（14 张核心数据表）+ Redis 缓存 + 文件存储。'
        '⑤ 集成层：对接企业微信 API（消息推送/OAuth 登录/群机器人）和 DeepSeek API。')

    ptxt(doc, '3.3 AI 能力架构')
    add_img(doc, '06_ai_arch.png', 'AI 能力架构图（ppt-generator 生成）', 5.5)
    doc.add_paragraph(
        'AI 能力层采用四层栈架构：'
        '底层为 DeepSeek 大语言模型引擎；'
        '第二层为 Dify AI 编排平台（知识库管理、RAG 检索、日志追踪）；'
        '第三层为核心能力层，包括 Prompt 模板引擎（6 类文档生成模板）、'
        '知识库（RAG 检索增强生成）和 LayoutTemplate 模板系统（23 套专业布局）；'
        '顶层为输出层，提供智能问答、文档生成、PPT 生成、每日一学内容等能力。')

    doc.add_paragraph(
        '技术实现方面，底层引擎通过 DeepSeek API（兼容 OpenAI SDK）调用，'
        'AI 编排层使用 Dify 平台管理知识库和 Prompt，'
        'PPT 渲染层分别使用 svg_to_pptx 引擎（SVG 模式）和 '
        'gpt-image-2 API（图像模式），形成双路径覆盖。')

    ptxt(doc, '3.4 信息架构')
    add_img(doc, '08_ia.png', '信息架构图（ppt-generator 生成）', 5.5)
    doc.add_paragraph(
        '信息架构将功能归为 7 大模块：工作台、团务管理、组织生活、'
        'AI Agent、每日一学、消息通知、数据分析。'
        '每个模块按' + LQ + '任务闭环' + RQ + '组织——'
        '从创建到执行到归档到数据分析，形成完整工作流。')

    # ----- ★ 四、PPT 双模式生成引擎 -----
    doc.add_page_break()
    h(doc, '★ 四、PPT 双模式生成引擎', 1)
    doc.add_paragraph(
        'PPT 生成是团支书的高频需求场景。'
        '本平台提供了两种 AI PPT 生成路径，覆盖不同使用场景。')
    add_img(doc, '07_ppt_flow.png', 'AI Agent PPT 生成流程（ppt-generator 生成）', 5.5)

    ptxt(doc, '4.1 模式一：SVG 模板生成模式（可编辑优先）')
    doc.add_paragraph()
    doc.add_paragraph(
        '【设计目标】生成可在 Office/WPS 中编辑修改的 PPTX 文件，适用于需要后续调整内容的场景。')
    doc.add_paragraph()
    doc.add_paragraph('【技术流程】')
    for step in [
        '用户输入主题和页数要求，选择布局模板和学校 Logo',
        '系统将所选模板的完整 design_spec 设计规范（配色/字体/布局约束）注入提示词',
        'DeepSeek 基于模板规范生成结构化的 SVG 页面代码',
        'svg_to_pptx 引擎进行 SVG 后处理（图标嵌入、路径优化、结构验证）',
        'python-pptx 将每页 SVG 渲染构建为标准 .pptx 文件',
        '在每页幻灯片右上角叠加学校 Logo',
        '输出可在 Office/WPS 中编辑的 PPTX 文件',
    ]:
        doc.add_paragraph(f'  • {step}')
    doc.add_paragraph()
    doc.add_paragraph('【关键特性】')
    for item in [
        '可编辑输出：生成的 PPTX 中文字为文本框、图片为独立元素，支持自由修改',
        '模板驱动：23 套模板提供精确的配色/字体/布局约束，保证专业品质',
        'Logo 叠加：学校 Logo 自动透明化处理后叠加到每页',
        '知识库融合：上传的团建材料可作为 PPT 内容来源',
    ]:
        doc.add_paragraph(f'  • {item}')

    ptxt(doc, '4.2 模式二：gpt-image-2 高质量渲染模式（视觉优先）')
    doc.add_paragraph()
    doc.add_paragraph(
        '【设计目标】生成视觉精美的 PPT 图像，适用于路演、答辩等对视觉效果要求较高的场景。')
    doc.add_paragraph()
    doc.add_paragraph('【技术流程】')
    for step in [
        'DeepSeek 根据用户输入生成结构化的 PPT 大纲',
        '每页构建包含封面参考图和风格描述的专用提示词',
        '逐页调用 gpt-image-2 模型生成 1920×1080 高清 PNG 图片',
        '封面图作为参考图传入每页，确保整套风格统一',
        '所有页面渲染完成后，将 PNG 组装为标准 PPTX 文件',
        '支持长图预览模式，单次调用生成长图',
    ]:
        doc.add_paragraph(f'  • {step}')
    doc.add_paragraph()
    doc.add_paragraph('【关键特性】')
    for item in [
        '视觉精美：gpt-image-2 生成高清图片，细节丰富',
        '风格统一：封面图作为参考图传入每页，双通道保持一致性',
        '自由创意：不受模板限制，AI 自主决定配色和视觉风格',
        '高分辨率：1920×1080，投影展示效果出色',
    ]:
        doc.add_paragraph(f'  • {item}')

    ptxt(doc, '4.3 双模式对比与适用场景')
    doc.add_paragraph()
    tbl(doc,
        ['对比维度', '模式一：SVG 模板模式', '模式二：gpt-image-2 模式'],
        [
            ['输出类型', '可编辑 PPTX', '高清 PNG → PPTX'],
            ['编辑能力', '文字/图片均可修改', '不可直接编辑'],
            ['风格控制', '模板规范精确约束', '封面图 + 自然语言描述'],
            ['适用场景', '日常工作汇报、材料提交', '路演、答辩、展示汇报'],
            ['依赖技术', 'DeepSeek + LayoutTemplate + svg_to_pptx', 'DeepSeek + gpt-image-2 API'],
        ])
    doc.add_paragraph(
        '两种模式互补——需要编辑时用 SVG 模式，追求视觉效果时用 gpt-image-2 模式。')

    ptxt(doc, '4.4 PPT 模板系统（23 套专业布局）')
    doc.add_paragraph(
        '模板系统是 SVG 模式的基础设施，来源于 ppt-master 设计系统，'
        '包含 23 套专业布局模板，每套含 5 个标准页面（封面/章节/目录/内容/尾页）'
        '和完整的 design_spec.md 设计规范文件。')

    tbl(doc,
        ['模板类别', '数量', '适用场景', '色系特征'],
        [
            ['党政 (government)', '2 套', '团课、思想学习', '红/金色系'],
            ['学术 (academic)', '3 套', '学术汇报、答辩', '蓝/白色系'],
            ['科技 (tech)', '5 套', '技术分享、创新展示', '深蓝/青色系'],
            ['商务 (business)', '7 套', '工作总结、项目汇报', '深蓝/灰色系'],
            ['特色 (special)', '6 套', '医疗/心理/校园活动', '多元化'],
        ])
    doc.add_paragraph(
        '设计规范涵盖色彩系统（HEX 值）、排版规范（字体/字号/行距）、'
        '布局规则（版心/边距/内容区域）和 SVG 约束（viewBox/安全区域）。'
        '生成时规范通过提示词注入 DeepSeek，确保输出严格遵循设计风格。')

    # ----- 五、AI Agent 全链路能力 -----
    doc.add_page_break()
    h(doc, '五、AI Agent 全链路能力', 1)
    doc.add_paragraph(
        '除 PPT 生成外，AI Agent 模块还提供以下能力：')

    ptxt(doc, '5.1 知识库管理')
    doc.add_paragraph(
        '知识库模块解决团务工作中经验传承的问题。'
        '支持上传 PDF/Word/TXT 等格式文件（通过 Dify 知识库 API 对接），'
        'AI 自动进行文本提取、摘要生成和标签分类。'
        '采用 RAG（检索增强生成）架构——用户提问时系统首先从知识库向量检索最相关文档，'
        '注入提示词上下文后由 DeepSeek 生成回答，确保回答基于上传的原始材料。')

    ptxt(doc, '5.2 智能问答')
    doc.add_paragraph(
        '基于 RAG 的知识问答功能，团支书可随时向 AI 提问团务相关问题，'
        'AI 根据知识库中的政策文件和活动记录给出精确回答。')

    ptxt(doc, '5.3 AI 文档生成（6 类 Prompt 模板）')
    doc.add_paragraph(
        '后端内置 6 类团务文档 Prompt 生成模板（见 ai_service.py 的 PROMPT_TEMPLATES），'
        '覆盖新闻稿、会议纪要、活动策划、工作总结、推优意见、摘要提炼等场景。'
        '输入主题和要点后，AI 自动参照模板规范生成格式规范的文档。')

    tbl(doc,
        ['文档类型', '输入要求', '输出格式'],
        [
            ['新闻稿', '活动名称 + 关键要点', '300-500 字完整新闻稿'],
            ['会议纪要', '议程 + 讨论要点', '格式规范的会议纪要'],
            ['活动策划', '主题 + 要求', '含流程和预算的完整策划'],
            ['工作总结', '时间段 + 重点内容', '条理清晰的总结报告'],
            ['推优意见', '团员信息 + 表现', '规范的推荐意见'],
            ['摘要提炼', '长文本内容', '100 字以内精炼摘要'],
        ])

    # ----- 六、技术创新与效益分析 -----
    doc.add_page_break()
    h(doc, '六、技术创新与效益分析', 1)

    ptxt(doc, '6.1 技术实现方案')
    doc.add_paragraph('核心技术栈：')

    tbl(doc,
        ['层级', '技术选型', '说明'],
        [
            ['前端', 'React 18 + TypeScript + Ant Design 5.x', '12 个页面模块，响应式布局'],
            ['后端', 'Python FastAPI + SQLAlchemy 1.4', '14 个 API 端点模块'],
            ['数据库', 'MySQL 8.0（14 张核心表）+ Redis 7', 'Persistent + Cache'],
            ['AI 引擎', 'DeepSeek API（兼容 OpenAI SDK）', 'Prompt 模板 + RAG'],
            ['AI 编排', 'Dify（知识库管理 + RAG 检索）', 'Prompt 调试 + 日志追踪'],
            ['PPT SVG 路径', 'DeepSeek → LayoutTemplate → svg_to_pptx', '可编辑 PPTX 输出'],
            ['PPT 图像路径', 'DeepSeek + gpt-image-2 API', '高清视觉渲染'],
            ['消息推送', '企业微信 API（自建应用）', '消息推送 + OAuth + 群机器人'],
            ['部署', 'Docker Compose + 外部 Dify 网络', '容器化、水平扩展'],
        ])

    doc.add_paragraph('14 张核心数据表：')
    for t in ['users（用户）', 'members（团员档案）', 'dues（团费）', 'transfers（组织关系）',
              'meetings（会议）', 'meeting_attendees（签到）', 'activities（活动）',
              'activity_participants（参与）', 'notifications（消息）',
              'ai_documents（AI 文档）', 'knowledge_documents（知识库）',
              'learning_tasks（学习任务）', 'learning_submissions（打卡）',
              'layout_templates（模板配置）']:
        doc.add_paragraph(f'  • {t}')

    ptxt(doc, '6.2 核心创新点')
    doc.add_paragraph()
    tbl(doc,
        ['创新点', '技术内涵', '差异化价值'],
        [
            ['PPT 双模式引擎', 'SVG 模板 + gpt-image-2 两种生成路径', '覆盖可编辑和高质量两种需求'],
            ['AI 全流程赋能', 'DeepSeek 驱动多模块，6 类 Prompt 模板', '传统团务系统无 AI 能力'],
            ['知识库 + Agent', 'RAG 技术 + Dify 知识库管理', '经验数字化传承'],
            ['企业微信集成', '消息推送 + OAuth 登录 + 群机器人', '基于校园主流沟通平台'],
        ])

    ptxt(doc, '6.3 效益分析')
    add_img(doc, '09_benefits.png', '效益预测对比（ppt-generator 生成）', 5.5)
    doc.add_paragraph()
    doc.add_paragraph(
        '以下为基于技术指标的预期效益分析，'
        '具体效果需在实际部署后通过用户测试验证：')

    tbl(doc,
        ['业务场景', '传统方式预估耗时', 'AI 辅助预估耗时', '预期效果'],
        [
            ['新闻稿撰写', '约 30 分钟', '约 10 秒', '大幅缩短撰写时间'],
            ['活动策划', '约 2 小时', '约 10 分钟', '效率显著提升'],
            ['会议纪要', '约 30 分钟', '即时', '实时生成'],
            ['通知触达率', '微信群（无法追踪）', '企微直达 + 阅读回执', '触达可量化'],
            ['经验传承', '口头交接', '知识库 RAG 查询', '可持续访问'],
            ['PPT 制作', '数小时', '60-120 秒', '分钟级生成'],
        ])

    doc.add_paragraph(
        '效率提升之外，更重要的价值在于：AI 消化事务性工作后，'
        '团支书可以将精力回归到' + LQ + '服务青年' + RQ + '的核心职责上。'
        '同时，知识库的建立使工作经验得以数字化沉淀，'
        '从根本上解决了换届断档问题。')

    # ----- 总结与展望 -----
    doc.add_page_break()
    h(doc, '总结与展望', 1)

    doc.add_paragraph('项目当前已完成核心功能开发，包括：')
    for item in [
        '14 张数据表、14 个 API 端点模块、12 个前端页面模块',
        '23 套专业 PPT 布局模板，支持 Logo 叠加',
        '双模式 PPT 生成引擎（SVG 模板模式 + gpt-image-2 高质量模式）',
        '6 类 AI 文档 Prompt 模板（新闻稿/纪要/策划/总结/推优/摘要）',
        '知识库 RAG + 智能问答',
        '企业微信消息推送与 OAuth 登录集成',
        'Docker Compose 一键部署',
    ]:
        doc.add_paragraph(f'  • {item}')

    doc.add_paragraph()
    doc.add_paragraph('未来规划：')
    tbl(doc,
        ['阶段', '计划内容'],
        [
            ['近期', '接入实际用户试用，通过 UCD 方法采集真实数据，迭代优化'],
            ['中期', '数据大屏、移动端适配优化、AI 语音交互'],
            ['远期', '跨支部/跨校数据互通、AI 工作建议推荐'],
        ])

    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('━' * 20); r.font.color.rgb = R
    doc.add_paragraph()
    doc.add_paragraph(
        '本平台以' + LQ + 'AI 减负，数据驱动' + RQ + '为核心理念，'
        '以 PPT 双模式生成引擎为核心创新，'
        '通过深度融合大语言模型能力，'
        '为高校团支书打造覆盖全流程工作的智能化管理平台。'
        '项目所有功能均已完成代码实现，'
        '将在后续阶段通过实际用户测试验证和优化。')

    # ========== SAVE ==========
    doc.save(OUT)
    print(f'Done: {OUT}')
    print(f'Size: {os.path.getsize(OUT) // 1024} KB')


if __name__ == '__main__':
    main()