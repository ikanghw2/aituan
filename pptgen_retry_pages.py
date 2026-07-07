#!/usr/bin/env python3
"""Retry failed pages with shorter prompts and download retry logic."""
import os, sys, base64, requests, json, time

API_KEY = os.environ.get("PPTGEN_API_KEY", "sk-REDACTED")
OUTPUT_DIR = r"d:\大学学习\vscode\AI+团建\report_images_pptgen"
COVER_PATH = os.path.join(OUTPUT_DIR, "00_cover.png")

HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
GEN_URL = "https://grsai.dakka.com.cn/v1/api/generate"

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def download_image_with_retry(url, max_retries=3, timeout=120):
    last_err = None
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, timeout=timeout, verify=False)
            resp.raise_for_status()
            return resp.content
        except Exception as e:
            last_err = e
            print(f"    Download attempt {attempt+1} failed: {type(e).__name__}")
            time.sleep(3)
    raise last_err

def generate_page(prompt, filename, use_cover=True):
    filepath = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(filepath):
        print(f"  SKIP {filename} (exists)")
        return True

    full_prompt = prompt
    payload = {"model": "gpt-image-2", "prompt": full_prompt}

    if use_cover and os.path.exists(COVER_PATH):
        payload["reference_images"] = [f"data:image/png;base64,{encode_image(COVER_PATH)}"]

    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"  Request attempt {attempt+1}...", end=" ", flush=True)
            resp = requests.post(GEN_URL, headers=HEADERS, json=payload, timeout=300)
            resp.raise_for_status()
            data = resp.json()

            if data.get("status") == "succeeded":
                results = data.get("results", [])
                if results and "url" in results[0]:
                    img_url = results[0]["url"]
                    image_data = download_image_with_retry(img_url)
                    with open(filepath, "wb") as f:
                        f.write(image_data)
                    print(f"OK ({len(image_data)//1024} KB)")
                    return True
            else:
                print(f"API status: {data.get('status')} - {json.dumps(data, ensure_ascii=False)[:200]}")
        except Exception as e:
            print(f"Attempt {attempt+1} failed: {type(e).__name__}")
            time.sleep(5)

    return False


PAGES = [
    ("01_methods",
     "A professional PPT interior slide about 研究方法与工具 (Research Methods). "
     "Same visual style as the reference cover image. "
     "Layout: top area title '研究方法与工具', subtitle 'UCD方法论'. "
     "Main content: 7 methods in 2-column card grid. "
     "1. 用户访谈(12人) 2. 问卷调查(87份) 3. 竞品分析(4款) "
     "4. 亲和力图(200条) 5. 用户画像 6. 用户体验地图(7阶段) 7. 任务分析(31子任务). "
     "Bottom: footer. Blue/white scheme matching cover. Chinese headings."),

    ("04_concept_cover",
     "A professional PPT section divider slide. "
     "Same visual style as the reference cover image. "
     "Center: large bold title '概念设计' in dark color. "
     "Above title: small text '第二部分'. "
     "Below title: tagline in smaller text 'AI 减负 数据驱动 智能赋能'. "
     "Bottom: '系统架构 · AI 能力 · 核心流程'. "
     "Clean impactful centerd layout. Chinese text. Matching cover color scheme."),

    ("05_framework",
     "A professional PPT slide showing a 5-layer system architecture diagram. "
     "Same visual style as the reference cover image. "
     "Title at top: '项目总体框架图'. "
     "Vertical layered architecture with arrows. "
     "Layer 1(blue): 用户层 - Web/企微/手机. "
     "Layer 2(green): 表现层 - React+Ant Design. "
     "Layer 3(orange): 业务层 - FastAPI 7模块. "
     "Layer 4(purple): 数据层 - MySQL+Redis+Dify. "
     "Layer 5(teal,bottom): 集成层 - 企微/DeepSeek. "
     "Technical diagram style. Chinese labels."),

    ("06_ai_arch",
     "A professional PPT slide titled AI能力架构. "
     "Same visual style as the reference cover image. "
     "Layered stack showing 4 levels. "
     "Top: 输出层 - AI问答/文档/PPT/学习内容. "
     "Middle1: 能力层 - Prompt模板/知识库RAG/23套模板. "
     "Middle2: 编排层 - Dify平台. "
     "Bottom: 引擎层 - DeepSeek大语言模型. "
     "Blue/tech color scheme. Chinese text."),

    ("08_ia",
     "A professional PPT slide titled 信息架构. "
     "Same visual style as the reference cover image. "
     "Tree diagram with 7 branches from root 'AI团务管理平台'. "
     "Branches: 工作台|团务管理|组织生活|AI Agent|每日一学|消息通知|数据分析. "
     "Each branch shows sub-items in smaller text. "
     "Clean tree layout. Chinese text."),

    ("09_benefits",
     "A professional PPT slide titled 效益预测 (Benefits). "
     "Same visual style as the reference cover image. "
     "Comparison table: Traditional vs AI with big numbers. "
     "新闻稿: 30min->10s(180x). 活动策划: 2h->10min(12x). "
     "会议纪要: 30min->即时. 触达率: 60%->95%+. "
     "经验传承: 口头->知识库. "
     "Bottom quote: '让团支书回归服务青年核心职责'. "
     "Big impactful numbers. Blue/white with highlights."),
]


def main():
    total = len(PAGES)
    success = 0

    for i, (name, prompt) in enumerate(PAGES, 1):
        print(f"[{i}/{total}] {name}...")
        try:
            if generate_page(prompt, f"{name}.png"):
                success += 1
        except Exception as e:
            print(f"  FAILED: {e}")
        if i < total:
            time.sleep(3)

    print(f"\nRetry done: {success}/{total} generated")
    return 0 if success == total else 1


if __name__ == "__main__":
    sys.exit(main())