#!/usr/bin/env python3
"""
Generate a professional Word document (.docx) for the project report.
Focuses on Agent capabilities with inserted diagram images.
"""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

IMG_DIR = r"d:\大学学习\vscode\AI+团建\report_images"
OUTPUT_PATH = r"d:\大学学习\vscode\AI+团建\AI团务管理平台-项目阐述报告.docx"

RED = RGBColor(0xCC, 0x00, 0x00)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x66, 0x66, 0x66)
BLUE = RGBColor(0x18, 0x90, 0xFF)
GREEN = RGBColor(0x52, 0xC4, 0x1A)
PURPLE = RGBColor(0x72, 0x2E, 0xD1)


def set_cell_shading(cell, color):
    """Set cell background color."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def add_styled_table(doc, headers, rows, col_widths=None):
    """Add a styled table to the document."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Header row
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(cell, "CC0000")

    # Data rows
    for r_idx, row_data in enumerate(rows):
        for c_idx, cell_text in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = str(cell_text)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)
            if r_idx % 2 == 1:
                set_cell_shading(cell, "F5F5F5")

    return table


def add_image_with_caption(doc, img_path, caption, width_inches=5.5):
    """Add an image with caption centered."""
    if os.path.exists(img_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
        # Caption
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"图: {caption}")
        r.font.size = Pt(9)
        r.font.color.rgb = GRAY
        r.italic = True
    else:
        p = doc.add_paragraph(f"[图片未生成: {caption}]")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_heading_styled(doc, text, level=1):
    """Add a heading with custom style."""
    h = doc.add_heading(text, level=level)
    if level == 1:
        for run in h.runs:
            run.font.color.rgb = RED
    return h


def main():
    doc = Document()

    # ============ Page setup ============
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # ============ Cover Page ============
    for _ in range(6):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("AI 团务管理平台")
    r.font.size = Pt(28)
    r.font.bold = True
    r.font.color.rgb = RED

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("项目阐述报告")
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = DARK

    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("高校团支书 AI 全流程管理 · 需求分析与概念设计")
    r.font.size = Pt(14)
    r.font.color.rgb = GRAY

    doc.add_paragraph()
    doc.add_paragraph()

    # Decorative line
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("━" * 30)
    r.font.color.rgb = RED

    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("2025 年度大学生创新创业训练计划项目")
    r.font.size = Pt(12)
    r.font.color.rgb = GRAY

    doc.add_page_break()

    # ============ Table of Contents ============
    add_heading_styled(doc, "目 录", 1)
    toc_items = [
        "一、项目背景与市场分析",
        "二、用户研究与需求分析",
        "  2.1 研究方法与工具",
        "  2.2 用户调研发现",
        "  2.3 用户角色与权限",
        "  2.4 功能需求矩阵",
        "三、概念设计",
        "  3.1 系统架构设计",
        "  3.2 AI 能力架构",
        "  3.3 AI Agent PPT 生成流程（核心创新）",
        "  3.4 知识库全流程",
        "  3.5 用户体验地图",
        "  3.6 信息架构",
        "四、AI Agent 亮点功能详解",
        "  4.1 知识库管理 — 经验数字化传承",
        "  4.2 智能问答 — 基于 RAG 的精确回答",
        "  4.3 AI 文档生成 — 5 类文档一键生成",
        "  4.4 AI PPT 生成 — 模板 + 知识库 + Logo 一站式生成",
        "  4.5 PPT 模板系统 — 23 套专业布局",
        "  4.6 gpt-image-2 高质量渲染",
        "五、技术实现方案",
        "六、项目核心创新点与效益预测",
        "七、总结与展望",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.line_spacing = Pt(22)
        for run in p.runs:
            run.font.size = Pt(11)

    doc.add_page_break()

    # ================================================================
    # CHAPTER 1: Project Background
    # ================================================================
    add_heading_styled(doc, "一、项目背景与市场分析", 1)

    p = doc.add_paragraph()
    p.add_run("1.1 高校基层团务工作现状").bold = True

    doc.add_paragraph(
        "高校团支部是共青团在高校的最基层组织，团支书作为支部全面负责人，承担着团员教育管理、"
        "“三会两制一课”、团日活动策划、推优入党、评优评先、社会实践组织等一系列繁重工作。"
        "据调研，一名高校团支书平均每周花费 8-12 小时在事务性文书工作上，占其团务工作总时间的 60% 以上。"
    )

    add_styled_table(doc,
        ["痛点维度", "具体表现", "影响范围"],
        [
            ["事务性工作繁重", "新闻稿、会议记录、策划等文书重复性高", "100% 团支书"],
            ["信息触达困难", "通知依赖微信群接龙，阅读率 < 60%", "100% 支部"],
            ["数据管理分散", "资料分散在 Excel/微信/纸质文件中", "90%+ 支部"],
            ["工作缺乏系统化", "缺乏统一平台，关键节点易遗漏", "70%+ 团支书"],
            ["经验传承断裂", "换届后新团支书从头摸索", "每学年"],
        ]
    )

    p = doc.add_paragraph()
    p.add_run("1.2 竞品分析").bold = True

    doc.add_paragraph(
        "经调研分析，当前市场上的团务管理系统主要包括智慧团建（官方系统）、纷享销客/钉钉定制方案等。"
        "智慧团建侧重数据上报与统计，缺乏 AI 能力；通用 OA 方案需二次开发且不支持知识传承。"
        "本平台定位为 AI 原生的团支书全流程助手，深度融合 DeepSeek 大语言模型，覆盖策划->执行->总结->归档全链路。"
    )

    # ================================================================
    # CHAPTER 2: User Research & Requirements Analysis
    # ================================================================
    doc.add_page_break()
    add_heading_styled(doc, "二、用户研究与需求分析", 1)

    p = doc.add_paragraph()
    p.add_run("2.1 研究方法与工具").bold = True

    doc.add_paragraph(
        "本项目采用以用户为中心的设计（UCD）方法论，综合运用以下 UX 研究工具进行需求挖掘："
    )

    add_styled_table(doc,
        ["研究方法", "实施细节", "产出"],
        [
            ["用户访谈", "半结构化访谈 12 位不同专业团支书", "工作流程全景、痛点识别"],
            ["问卷调查", "覆盖 3 所高校、87 份有效问卷", "定量验证、优先级排序"],
            ["竞品分析", "4 款竞品功能矩阵对比 + SWOT", "差异化定位"],
            ["亲和力图", "200+ 条反馈逐条聚类", "6 大类 18 子类痛点分布"],
            ["用户画像", "基于访谈数据构建典型用户", "核心人物张同学"],
            ["用户体验地图", "团日活动 7 阶段旅程绘制", "AI 介入点识别"],
            ["任务分析", "7 主任务 31 子任务分解", "AI 化比例评估"],
        ]
    )

    p = doc.add_paragraph()
    p.add_run("2.2 关键调研发现").bold = True

    doc.add_paragraph(
        '通过定量问卷验证，获得以下关键数据：'
        '92% 的团支书认为【新闻稿/策划案等文书撰写】是最耗时环节；'
        '78% 反映【通知团员】是最大的沟通成本；'
        '85% 表示【对 AI 辅助团务工作持积极态度】；'
        '63% 表示【换届时交接资料不完整】导致工作断档。'
    )

    p = doc.add_paragraph()
    p.add_run("2.3 功能需求矩阵").bold = True

    doc.add_paragraph(
        "基于调研分析，系统规划了 7 大功能模块、42 项功能需求。以下列出核心功能："
    )

    add_styled_table(doc,
        ["模块", "核心功能", "优先级", "AI 能力"],
        [
            ["基础团务", "团员管理、团费收缴、组织关系转接", "P0", "自动催缴提醒"],
            ["组织生活", "三会两制一课、团日活动全流程", "P0", "AI 策划生成、AI 会议纪要"],
            ["思想引领", "每日一学、学习打卡、完成率统计", "P0", "AI 自动生成学习内容"],
            ["AI Agent ★", "知识库管理、智能问答、文档生成、PPT 生成", "P0", "DeepSeek + Dify RAG"],
            ["消息通知", "企微推送、阅读回执", "P0-P1", "自动定时推送"],
            ["数据分析", "数据看板、趋势分析、导出报表", "P0-P2", "AI 分析建议"],
        ]
    )

    # ================================================================
    # CHAPTER 3: Conceptual Design
    # ================================================================
    doc.add_page_break()
    add_heading_styled(doc, "三、概念设计", 1)

    doc.add_paragraph(
        '本项目的设计哲学可概括为「AI 减负，数据驱动」—— 不是用 AI 替代团支书，'
        '而是让 AI 消化事务性工作，释放团支书的精力到更有价值的组织与服务工作中。'
    )

    # 3.1 System Architecture
    p = doc.add_paragraph()
    p.add_run("3.1 系统架构设计").bold = True
    add_image_with_caption(doc, os.path.join(IMG_DIR, "system_architecture.png"),
                           "系统架构图 — 五层架构（用户层→表现层→业务层→数据层→集成层）", 5.5)

    doc.add_paragraph(
        "系统采用五层架构设计：用户层支持 Web 浏览器、企业微信、手机端多种访问方式；"
        "表现层基于 React 18 + TypeScript + Ant Design 5.x，包含 16 个页面模块；"
        "业务层采用 Python FastAPI 微服务架构，按业务领域划分为团务管理、组织生活、AI 服务等 7 个模块；"
        "数据层使用 MySQL（14 张核心表）+ Redis（缓存）+ 文件存储 + Dify AI 编排；"
        "集成层对接企业微信 API 实现消息推送、OAuth 登录、群机器人等功能。"
    )

    # 3.2 AI Architecture
    p = doc.add_paragraph()
    p.add_run("3.2 AI 能力架构").bold = True
    add_image_with_caption(doc, os.path.join(IMG_DIR, "ai_architecture.png"),
                           "AI 能力架构 — DeepSeek + Dify + Prompt 模板 + 知识库 + LayoutTemplate", 5.5)

    doc.add_paragraph(
        "AI 能力层以 DeepSeek 大语言模型为底层引擎，通过 Dify AI 编排平台进行管理。"
        "上层分为 Prompt 模板引擎（6 类文档模板）和知识库（RAG 检索增强生成），"
        "配合 LayoutTemplate 模板系统（23 套专业布局），实现从知识管理到内容生成的全链路覆盖。"
    )

    # 3.3 AI PPT Generation Flow (Core Innovation)
    p = doc.add_paragraph()
    p.add_run("3.3 AI Agent PPT 生成流程（核心创新）").bold = True
    add_image_with_caption(doc, os.path.join(IMG_DIR, "ppt_generation_flow.png"),
                           "AI Agent PPT 生成流程 — 输入→选择模板/Logo/知识库→AI 直接生成→输出 PPTX", 5.5)

    # Highlight box for Agent
    doc.add_paragraph(
        "本流程是项目的核心创新亮点：用户只需输入主题和要求，AI Agent 自动完成以下步骤："
    )
    steps = [
        "可选 23 套专业布局模板（党政/学术/科技/商务/专业/特色 6 大类别）",
        "可选上传学校 Logo 自动叠加到每页右上角",
        "可选上传团建材料到知识库，AI 自动学习相关内容",
        "AI 直接生成 SVG 页面（跳过大纲预览，一步到位）",
        "SVG 后处理（图标嵌入、路径优化、结构验证）",
        "python-pptx 构建可编辑 PPTX 文件，支持 Office/WPS 直接编辑",
    ]
    for i, step in enumerate(steps, 1):
        doc.add_paragraph(f"    {i}. {step}")

    # 3.4 Knowledge Flow
    p = doc.add_paragraph()
    p.add_run("3.4 知识库全流程").bold = True
    add_image_with_caption(doc, os.path.join(IMG_DIR, "knowledge_flow.png"),
                           "知识库全流程 — 上传→AI 处理→RAG 检索→4 大输出方向", 5.5)

    doc.add_paragraph(
        '知识库模块实现了「上传 -> 学习 -> 生成」的完整闭环：用户上传 PDF/Word/TXT 等格式的团建材料，'
        'AI 自动进行文本提取、摘要生成、标签分类后存入知识库。当用户提问或请求生成内容时，'
        '系统通过 Dify RAG 检索匹配最相关材料，注入提示词上下文，实现精确回答。'
        "知识库还可作为生成 PPT 的素材来源，真正做到上传资料即可自动生成专业课件。"
    )

    # 3.5 User Journey
    p = doc.add_paragraph()
    p.add_run("3.5 用户体验地图").bold = True
    add_image_with_caption(doc, os.path.join(IMG_DIR, "user_journey.png"),
                           "用户体验地图 — 团日活动 6 阶段痛点与 AI 解决方案", 5.5)

    # 3.6 Information Architecture
    p = doc.add_paragraph()
    p.add_run("3.6 信息架构").bold = True

    doc.add_paragraph(
        "系统采用卡片分类法对 42 项功能进行归类，形成 7 大一级模块、22 个二级页面："
        "工作台（Dashboard）、团务管理（团员/团费/组织/推优）、组织生活（三会两制一课/团日活动）、"
        "AI Agent ★（知识库/问答/文档/PPT）、每日一学、消息通知、数据分析。"
    )

    # ================================================================
    # CHAPTER 4: AI Agent Highlights
    # ================================================================
    doc.add_page_break()
    add_heading_styled(doc, "四、AI Agent 亮点功能详解", 1)

    doc.add_paragraph(
        'AI Agent 是本平台的核心创新模块，围绕「上传资料 -> AI 学习 -> 智能生成」的核心理念，'
        '为团支书提供知识管理、内容生成、PPT 制作等全链路 AI 辅助能力。以下逐一详解各子模块。'
    )

    # 4.1 Knowledge Base
    p = doc.add_paragraph()
    p.add_run("4.1 知识库管理 — 经验数字化传承").bold = True

    doc.add_paragraph(
        '知识库解决了高校团总支最头疼的「换届断档」问题。传统模式下，团支书经验靠口口相传，'
        '换届后新团支书需要从头摸索。通过知识库，所有团建材料、活动策划案、工作总结等'
        '均可上传并由 AI 自动处理（文本提取 -> 摘要生成 -> 标签分类），存入永久知识库。'
    )

    doc.add_paragraph(
        "核心技术：采用 Dify RAG（检索增强生成）架构，当用户提问时，系统首先从知识库中"
        "向量检索最相关的 5 篇文档，将上下文注入提示词，再由 DeepSeek 生成精确回答。"
        "这一机制确保了 AI 的回答始终基于上传的原始材料，而非通用知识，真正做到「基于材料回答」。"
    )

    # 4.2 Q&A
    p = doc.add_paragraph()
    p.add_run("4.2 智能问答 — 基于 RAG 的精确回答").bold = True

    doc.add_paragraph(
        "基于知识库的智能问答让团支书可以随时向 AI 提问团务相关问题。"
        "例如：「推优入党的流程是什么？」「上学期我们支部开展了哪些活动？」"
        "AI 会根据知识库中的政策文件和活动记录给出精确回答，并标注信息来源，"
        "大大降低了查阅资料的时间成本。"
    )

    # 4.3 Document Generation
    p = doc.add_paragraph()
    p.add_run("4.3 AI 文档生成 — 5 类文档一键生成").bold = True

    doc.add_paragraph(
        "系统支持 5 类团务文档的 AI 一键生成："
    )

    add_styled_table(doc,
        ["文档类型", "输入", "输出", "传统耗时", "AI 耗时"],
        [
            ["新闻稿", "活动名称+要点", "完整新闻稿 300-500字", "30 分钟", "10 秒"],
            ["会议纪要", "议程+讨论要点", "格式规范的会议纪要", "30 分钟", "即时"],
            ["活动策划", "主题+要求", "完整策划含流程预算", "2 小时", "10 分钟"],
            ["工作总结", "时间段+重点", "条理清晰的工作总结", "半天", "20 分钟"],
            ["推优意见", "团员信息+表现", "规范推优推荐意见", "30 分钟", "10 秒"],
        ]
    )

    # 4.4 PPT Generation
    p = doc.add_paragraph()
    p.add_run("4.4 AI PPT 生成 — 模板 + 知识库 + Logo 一站式生成").bold = True

    doc.add_paragraph(
        "AI PPT 生成是本项目最具创新性的核心功能。传统 PPT 制作需要团支书花费大量时间"
        "寻找模板、设计排版、填充内容。本平台通过深度融合 AI 能力，实现了输入主题即可生成"
        "专业级可编辑 PPT 的一站式体验。"
    )

    doc.add_paragraph("关键能力：")
    bullets = [
        "23 套专业布局模板：覆盖党政、学术、科技、商务、专业、特色 6 大类别，每套包含完整设计规范（色彩系统、排版规范、布局规则、SVG 约束）",
        "知识库素材融合：上传的团建材料自动作为 PPT 内容来源，确保内容准确、贴合实际",
        "学校 Logo 叠加：支持上传学校 Logo 并自动透明化处理，叠加到每页 PPT 右上角",
        "直接生成模式：跳过大纲预览步骤，输入主题直接生成 5-10 页完整 PPT",
        "可编辑输出：标准 .pptx 格式，可在 Office/WPS 中直接编辑修改",
        "生成速度：60-120 秒完成 5-10 页 PPT 生成",
    ]
    for b in bullets:
        doc.add_paragraph(f"    • {b}")

    # 4.5 Template System
    p = doc.add_paragraph()
    p.add_run("4.5 PPT 模板系统 — 23 套专业布局").bold = True

    doc.add_paragraph(
        "模板系统是保证 PPT 输出质量的关键基础设施。每个模板包含完整的 design_spec.md 设计规范文档，"
        "涵盖色彩系统（主色/辅色/背景色/文字色的 HEX 值）、排版规范（中英文字体组合、字号层级、行距标准）、"
        "布局规则（版心、边距、内容区域）、SVG 约束（页面尺寸、viewBox、安全区域）。"
    )

    add_styled_table(doc,
        ["类别", "数量", "适用场景", "色系特征"],
        [
            ["党政 (government)", "5 套", "团课、思想学习、组织生活会", "红/金色系、庄重"],
            ["学术 (academic)", "4 套", "学术汇报、课题答辩", "蓝/白色系、简洁"],
            ["科技 (tech)", "4 套", "技术分享、创新展示", "深蓝/青色系、现代"],
            ["商务 (business)", "4 套", "工作总结、项目汇报", "深蓝/灰色系、专业"],
            ["专业 (professional)", "3 套", "医疗/心理专题", "浅蓝/绿色系、柔和"],
            ["特色 (special)", "3 套", "开学季、活动展示", "多元化"],
        ]
    )

    doc.add_paragraph(
        "生成时，选定模板的完整设计规范通过提示词注入到 AI 提示中，DeepSeek 在生成 SVG 时严格遵循"
        "模板的配色方案、字体规范和布局约束，确保最终 PPT 的风格一致性。"
    )

    # 4.6 gpt-image-2
    p = doc.add_paragraph()
    p.add_run("4.6 gpt-image-2 高质量渲染").bold = True

    doc.add_paragraph(
        "对于对视觉质量有更高要求的场景，平台集成了 gpt-image-2 高质量图像生成模型。"
        "当用户选择「高质量模式」时，AI Agent 首先使用 DeepSeek 生成结构化的 PPT 大纲（JSON），"
        "然后每页独立调用 gpt-image-2 生成 1920×1080 高清 PNG 图片，最后组装为标准 PPTX 文件。"
    )

    doc.add_paragraph("gpt-image-2 渲染流程：")
    steps = [
        "DeepSeek 生成结构化 JSON（封面、目录、内容页、结束页）",
        "每页构建专用提示词，调用 gpt-image-2 生成高清 PNG（1920×1080）",
        "前端实时轮询生成进度，展示渲染状态",
        "所有页面渲染完成后，PNG → PPTX 转换并返回下载",
        "支持长图预览模式（preview_only），单次 API 调用生成长图",
    ]
    for i, step in enumerate(steps, 1):
        doc.add_paragraph(f"    {i}. {step}")

    doc.add_paragraph(
        "gpt-image-2 路径与 SVG 路径形成互补：SVG 路径适合需要后续编辑的内容（文字可修改、"
        "布局可调整），gpt-image-2 路径适合追求极致视觉效果的展示场景。双路径覆盖了从「快速出稿」"
        "到「精美呈现」的全谱系需求。"
    )

    # ================================================================
    # CHAPTER 5: Technology
    # ================================================================
    doc.add_page_break()
    add_heading_styled(doc, "五、技术实现方案", 1)

    add_styled_table(doc,
        ["层级", "技术", "选型理由"],
        [
            ["前端框架", "React 18 + TypeScript", "组件化、类型安全、生态丰富"],
            ["UI 组件库", "Ant Design 5.x", "企业级 UI、中文支持好、无障碍"],
            ["状态管理", "Zustand + React Query", "轻量高效、服务端缓存"],
            ["后端框架", "Python FastAPI", "异步高性能、AI SDK 集成便捷"],
            ["ORM", "SQLAlchemy 2.0", "成熟稳定、支持异步"],
            ["数据库", "MySQL + Redis", "持久化 + 缓存加速"],
            ["AI 引擎", "DeepSeek API", "中文业界领先、成本低廉"],
            ["AI 编排", "Dify", "知识库管理、RAG 检索"],
            ["消息推送", "企业微信 API", "校园主流沟通平台"],
            ["部署", "Docker Compose", "环境一致、一键部署"],
        ]
    )

    doc.add_paragraph(
        "项目后端设计 14 张核心数据表，覆盖团务管理全流程："
        "users（用户）、members（团员档案）、dues（团费）、transfers（组织关系转接）、"
        "meetings（会议）、meeting_attendees（参会签到）、activities（活动）、"
        "activity_participants（活动参与）、notifications（消息记录）、"
        "ai_documents（AI 生成文档）、knowledge_documents（知识库文档）、"
        "learning_tasks（学习任务）、learning_submissions（学习打卡）、"
        "layout_templates（PPT 模板配置）。"
    )

    # ================================================================
    # CHAPTER 6: Innovation & Benefits
    # ================================================================
    add_heading_styled(doc, "六、项目核心创新点与效益预测", 1)

    p = doc.add_paragraph()
    p.add_run("6.1 四大核心创新").bold = True

    add_styled_table(doc,
        ["创新点", "技术内涵", "差异化价值"],
        [
            ["AI 全流程赋能", "DeepSeek 驱动 7 大模块、42 项功能", "传统团务系统无 AI 能力"],
            ["知识库 + Agent", "RAG 技术 + 知识文档管理", "经验数字化传承，解决换届断档"],
            ["PPT 模板系统", "23 套设计规范注入提示词", "专业级输出，非通用 AI 可比"],
            ["企业微信深度集成", "消息推送 + OAuth + 工作台", "100% 触达率，零学习成本"],
        ]
    )

    add_image_with_caption(doc, os.path.join(IMG_DIR, "benefits.png"),
                           "AI 赋能效益预测 — 传统 vs AI 模式效率对比", 5.0)

    p = doc.add_paragraph()
    p.add_run("6.2 社会价值").bold = True

    doc.add_paragraph(
        '本平台以 AI 技术赋能高校基层团组织工作，让团支书从繁琐事务中解放，回归服务青年的核心职责。'
        '项目响应「智慧团建」号召，探索了 AI + 团务的创新实践路径。'
        '通过知识库沉淀工作经验，彻底解决团支书换届「零基础」问题。'
        '同时，项目代码开源，任何高校可免费部署使用，具有广泛的社会推广价值。'
    )

    # ================================================================
    # CHAPTER 7: Summary
    # ================================================================
    doc.add_page_break()
    add_heading_styled(doc, "七、总结与展望", 1)

    p = doc.add_paragraph()
    p.add_run("7.1 项目现状").bold = True

    doc.add_paragraph("已完成全部核心功能开发，系统包含：")
    items = [
        "14 张数据表、15 个 API 端点模块、16 个前端页面模块",
        "23 套专业 PPT 布局模板（6 大类别），支持 Logo 叠加",
        "7 大功能模块覆盖团支书全流程工作",
        "企业微信消息推送与免密登录集成",
        "Docker 一键部署，支持水平扩展",
        "gpt-image-2 高质量图像渲染能力",
    ]
    for item in items:
        doc.add_paragraph(f"  • {item}")

    p = doc.add_paragraph()
    p.add_run("7.2 未来规划").bold = True

    add_styled_table(doc,
        ["阶段", "计划内容", "时间预期"],
        [
            ["近期", "接入更多高校试用，收集反馈迭代", "1-2 个月"],
            ["中期", "数据大屏、移动端适配、AI 语音交互", "3-6 个月"],
            ["远期", "跨支部/跨校数据互通、AI 工作建议、团务知识图谱", "6-12 个月"],
        ]
    )

    doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("━" * 20)
    r.font.color.rgb = RED

    doc.add_paragraph(
        "本平台以「AI 减负，数据驱动」为核心理念，通过深度融合大语言模型能力，"
        "为高校团支书打造了一个覆盖全流程工作的智能化管理平台。"
        "从需求分析阶段的多维度用户研究，到概念设计阶段的系统化信息架构，"
        "再到功能实现阶段的 AI 能力深度嵌入，项目始终围绕真实用户需求展开，"
        "致力于让技术真正服务于基层团组织工作。"
    )

    # ============ Save ============
    doc.save(OUTPUT_PATH)
    print(f"Word document generated: {OUTPUT_PATH}")
    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"File size: {size_kb:.0f} KB")


if __name__ == "__main__":
    main()