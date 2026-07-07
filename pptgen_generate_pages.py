#!/usr/bin/env python3
"""Generate all interior pages using gpt-image-2 with cover as reference."""
import os, sys, base64, requests, json, time

API_KEY = os.environ.get("PPTGEN_API_KEY", "sk-REDACTED")
OUTPUT_DIR = r"d:\大学学习\vscode\AI+团建\report_images_pptgen"
COVER_PATH = os.path.join(OUTPUT_DIR, "00_cover.png")

HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
GEN_URL = "https://grsai.dakka.com.cn/v1/api/generate"

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def download_image(url, timeout=120):
    resp = requests.get(url, timeout=timeout, verify=False)
    resp.raise_for_status()
    return resp.content

def generate_page(prompt, filename, use_cover=True):
    filepath = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(filepath):
        print(f"  SKIP {filename} (exists)")
        return True

    full_prompt = prompt + "\n\n16:9 widescreen format. High resolution 2K quality."
    payload = {"model": "gpt-image-2", "prompt": full_prompt}

    if use_cover and os.path.exists(COVER_PATH):
        b64 = encode_image(COVER_PATH)
        payload["reference_images"] = [f"data:image/png;base64,{b64}"]

    print(f"  Requesting...", end=" ", flush=True)
    resp = requests.post(GEN_URL, headers=HEADERS, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") == "succeeded":
        results = data.get("results", [])
        if results and "url" in results[0]:
            img_url = results[0]["url"]
            image_data = download_image(img_url)
            with open(filepath, "wb") as f:
                f.write(image_data)
            print(f"OK ({len(image_data)//1024} KB)")
            return True

    print(f"FAILED: {json.dumps(data, ensure_ascii=False)[:200]}")
    return False


PAGES = [
    ("01_methods",
     "A professional PPT interior slide titled 研究方法与工具 (Research Methods & Tools). "
     "Same visual style as the reference cover image. "
     "This is an interior content page. "
     "Layout: top 20% title area with bold dark text '研究方法与工具', "
     "20-25% subtitle 'UCD 以用户为中心的设计方法论', "
     "25-85% content area showing 7 research methods in a card-based grid layout with icons and brief descriptions, "
     "bottom 15% footer with decorative line. "
     "Content in card grid (2 columns, 4 rows): "
     "1. 用户访谈 - 12位团支书 - 半结构化访谈, "
     "2. 问卷调查 - 87份有效问卷 - 定量验证, "
     "3. 竞品分析 - 4款竞品 - SWOT分析, "
     "4. 亲和力图 - 200+条反馈 - 聚类分析, "
     "5. 用户画像 - 核心人物张同学 - 典型用户构建, "
     "6. 用户体验地图 - 7阶段旅程 - AI介入点识别, "
     "7. 任务分析 - 31子任务 - AI化比例评估. "
     "Use professional blue/white color scheme matching the cover. Chinese headings and text."),

    ("02_painpoints",
     "A professional PPT interior slide titled 痛点分析与AI破解方案 (Pain Points & AI Solutions). "
     "Same visual style as the reference cover image. "
     "Layout: top 20% title '痛点分析与AI破解方案', "
     "25-85% content with a comparison table: left column pain points, right column AI solutions. "
     "Row 1: 事务性工作繁重(占团务60%+) -> AI文档生成一键完成. "
     "Row 2: 信息触达困难(阅读率<60%) -> 企微推送直达95%+. "
     "Row 3: 数据管理分散(Excel/微信/纸质) -> 14张核心表统一管理. "
     "Row 4: 工作缺乏系统化(关键节点易遗漏) -> 7大模块全流程覆盖. "
     "Row 5: 学习形式单一(转发文章为主) -> AI每日一学个性化推送. "
     "Row 6: 经验传承断裂(换届从头摸索) -> 知识库数字化沉淀. "
     "Use professional blue/white with red accents for key numbers. Chinese text."),

    ("03_requirements",
     "A professional PPT interior slide titled 功能需求矩阵 (Requirements Matrix). "
     "Same visual style as the reference cover image. "
     "Layout: top 20% title '功能需求矩阵 - 7大模块42项功能', "
     "25-85% content showing a structured table with 6 modules. "
     "Module 1: 基础团务(P0) - 团员管理/团费收缴/组织关系转接/推优入党. "
     "Module 2: 组织生活(P0) - 三会两制一课/团日活动/AI策划/AI纪要. "
     "Module 3: 思想引领(P0) - 每日一学/AI学习内容/打卡/统计. "
     "Module 4: AI Agent(P0) - 知识库/智能问答/文档生成/PPT生成. "
     "Module 5: 消息通知(P0-P1) - 企微推送/群机器人/阅读回执. "
     "Module 6: 数据分析(P0-P2) - 支部看板/智能预警/数据导出. "
     "Highlight AI Agent module with a star marker. Blue/white scheme. Chinese text."),

    ("04_concept_cover",
     "A professional PPT section divider slide titled 概念设计 (Conceptual Design). "
     "Same visual style as the reference cover image. "
     "Center-top: small text '第二部分'. "
     "Middle: large bold title '概念设计'. "
     "Below title: tagline 'AI 减负 - 数据驱动 - 智能赋能'. "
     "Bottom: '系统架构 | AI 能力 | 核心流程'. "
     "Use same color scheme as cover. Clean impactful layout. Chinese text."),

    ("05_framework",
     "A professional PPT interior slide showing a 5-layer system architecture diagram. "
     "Same visual style as the reference cover image. "
     "Title at top: '项目总体框架图'. "
     "Layout: vertical layered architecture from top to bottom with downward arrows. "
     "Layer 1 (top, blue): 用户层 - Web浏览器 / 企业微信 / 手机端. "
     "Layer 2 (green): 表现层前端 - React 18 + TypeScript + Ant Design 5.x - 16个页面模块. "
     "Layer 3 (orange): 业务层后端 - Python FastAPI - 7个业务模块. "
     "Layer 4 (purple): 数据层 - MySQL 14表 + Redis + 文件存储 + Dify. "
     "Layer 5 (bottom, teal): 集成层 - 企业微信API / DeepSeek API. "
     "Use distinct colors for each layer. Arrows between layers. Professional technical diagram. Chinese text."),

    ("06_ai_arch",
     "A professional PPT interior slide titled AI能力架构 (AI Capability Architecture). "
     "Same visual style as the reference cover image. "
     "Layout: layered stack architecture. "
     "Top layer: 输出层 - AI问答/5类文档/AI PPT/每日一学内容. "
     "Middle layer 1: 能力层 - Prompt模板引擎(6类) + 知识库RAG + LayoutTemplate(23套). "
     "Middle layer 2: 编排层 - Dify AI编排平台(RAG检索/日志追踪/Prompt调试). "
     "Bottom layer: 引擎层 - DeepSeek大语言模型(中文能力强/推理成本低). "
     "Use layered architecture style with blue/tech color scheme. Chinese text."),

    ("07_ppt_flow",
     "A professional PPT interior slide titled AI Agent PPT生成流程 (AI PPT Generation Flow). "
     "Same visual style as the reference cover image. "
     "Title: 'AI Agent PPT生成流程 - 核心创新'. "
     "Layout: horizontal flow with 6 steps connected by rightward arrows. "
     "Step 1: 用户输入(主题+要求+页数). "
     "Step 2: 选择配置(模板23套/学校Logo/知识库素材). "
     "Step 3: AI直接生成(跳过大纲预览一步到位). "
     "Step 4: SVG后处理(图标嵌入/路径优化/验证). "
     "Step 5: PPTX构建(每页右上角Logo叠加). "
     "Step 6: 输出可编辑PPTX(Office/WPS). "
     "Below flow: metrics box '生成时间60-120秒 | 5-10页 | 23套模板'. "
     "Use blue/tech color scheme. Highlight as core innovation. Chinese text."),

    ("08_ia",
     "A professional PPT interior slide titled 信息架构 (Information Architecture). "
     "Same visual style as the reference cover image. "
     "Layout: tree/hierarchy diagram with root 'AI 团务管理平台' at top and 7 branches descending. "
     "Branch 1: 工作台(支部健康度/待办聚合/数据概览). "
     "Branch 2: 团务管理(团员/团费/组织关系/推优). "
     "Branch 3: 组织生活(三会两制一课/团日活动全流程). "
     "Branch 4: AI Agent(知识库/智能问答/文档生成/PPT生成). "
     "Branch 5: 每日一学(学习任务/打卡统计/定时推送). "
     "Branch 6: 消息通知(企微推送/阅读回执/群机器人). "
     "Branch 7: 数据分析(支部看板/趋势分析/数据导出). "
     "Clean tree diagram style. Highlight AI Agent with a star marker. Chinese text."),

    ("09_benefits",
     "A professional PPT interior slide titled 效益预测 (Benefits Forecast). "
     "Same visual style as the reference cover image. "
     "Title: 'AI赋能效益预测 - 传统 vs AI模式对比'. "
     "Layout: comparison table with big numbers showing before vs after. "
     "Row 1: 新闻稿撰写 - 传统30分钟 -> AI 10秒 (180倍提升). "
     "Row 2: 活动策划 - 传统2小时 -> AI 10分钟 (12倍提升). "
     "Row 3: 会议纪要 - 传统30分钟 -> AI 即时. "
     "Row 4: 通知触达率 - 传统60% -> AI 95%+. "
     "Row 5: 经验传承 - 传统口头交接 -> AI知识库沉淀. "
     "Bottom highlight box: '让团支书回归服务青年核心职责'. "
     "Use striking big numbers. Blue/white with red/green highlights. Chinese text."),
]


def main():
    total = len(PAGES)
    success = 0
    fail = 0

    for i, (name, prompt) in enumerate(PAGES, 1):
        print(f"[{i}/{total}] {name}...")
        try:
            ok = generate_page(prompt, f"{name}.png")
            if ok:
                success += 1
            else:
                fail += 1
        except Exception as e:
            print(f"  ERROR: {e}")
            fail += 1

        # Small delay between pages
        if i < total:
            time.sleep(2)

    print(f"\nDone: {success} success, {fail} failed")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())