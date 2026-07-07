"""
基于 gpt-image-2 的 PPT 图片生成服务。
核心流程：
  1. 预览模式：单次 API 调用生成封面图
  2. 完整模式：单次 API 调用生成一张含全部幻灯片的长图
  3. 将长图分割为单页 PNG，再生成 PPTX
"""

import os
import re
import json
import base64
import time
import requests
import urllib3
from typing import Optional, Dict, List
from app.core.config import settings
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Emu
from io import BytesIO

urllib3.disable_warnings()

# ── API 配置 ──
API_KEY = settings.IMAGE_GEN_API_KEY
API_KEY_FALLBACK = "sk-REDACTED"

# 三个 API 端点（按优先级）
# 1. Chat Completions API: 保留参考图效果最好（主用）
CHAT_API = "https://grsai.dakka.com.cn/v1/chat/completions"
# 2. Generate API（备用1）
GEN_API = "https://grsai.dakka.com.cn/v1/api/generate"
# 3. 中转站 Responses API（备用2）- 用户提供的 apifox 中转站
RELAY_API = "https://qmy27nhsd9.apifox.cn/452409160e0/v1/responses"

IMAGE_MODEL = "gpt-image-2"

# 默认 PPT 输出目录
OUTPUT_DIR = os.path.join(settings.UPLOAD_DIR, "ppt_images")


def _encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _download_image(img_url: str, timeout: int = 120) -> bytes:
    try:
        resp = requests.get(img_url, timeout=timeout)
        resp.raise_for_status()
        return resp.content
    except Exception:
        resp = requests.get(img_url, timeout=timeout, verify=False)
        resp.raise_for_status()
        return resp.content


def _gen_via_chat_api(prompt, aspect_ratio, resolution, reference_image_path) -> bytes:
    """Chat Completions 格式：将参考图内嵌到 messages 中，保留效果最好"""
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    full_prompt = prompt
    if aspect_ratio == "16:9":
        full_prompt += "\n\n16:9 widescreen format."
    if resolution == "2k":
        full_prompt += " High resolution 2K quality."

    content_parts = []
    if reference_image_path and os.path.exists(reference_image_path):
        b64 = _encode_image(reference_image_path)
        content_parts.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}", "detail": "high"}})
    content_parts.append({"type": "text", "text": full_prompt})

    payload = {"model": IMAGE_MODEL, "messages": [{"role": "user", "content": content_parts}], "max_tokens": 3000}
    resp = requests.post(CHAT_API, headers=headers, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()
    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")

    for pattern in [r'!\[image\]\((.+?)\)', r'https?://[^\s\)\]]+\.(png|jpg|jpeg|gif|webp)']:
        m = re.search(pattern, content)
        if m:
            return _download_image(m.group(0) if pattern.startswith('http') else m.group(1))
    if content.startswith("http"):
        return _download_image(content.strip())
    raise RuntimeError(f"Chat API: 无法提取图片 URL: {content[:200]}")


def _gen_via_gen_api(prompt, aspect_ratio, resolution, reference_image_path) -> bytes:
    """Generate API 格式"""
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    full_prompt = prompt
    if aspect_ratio == "16:9":
        full_prompt += "\n\n16:9 widescreen format."
    if resolution == "2k":
        full_prompt += " High resolution 2K quality."

    payload = {"model": IMAGE_MODEL, "prompt": full_prompt}
    if reference_image_path and os.path.exists(reference_image_path):
        b64 = _encode_image(reference_image_path)
        payload["reference_images"] = [f"data:image/png;base64,{b64}"]

    resp = requests.post(GEN_API, headers=headers, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") == "succeeded":
        results = data.get("results", [])
        if results and "url" in results[0]:
            return _download_image(results[0]["url"])
    raise RuntimeError(f"Generate API: 返回异常: {json.dumps(data, ensure_ascii=False)[:200]}")


def _gen_via_relay_api(prompt, aspect_ratio, resolution, reference_image_path) -> bytes:
    """中转站 Responses API 格式（OpenAI 兼容）"""
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    content_parts = [{"type": "text", "text": prompt}]
    if reference_image_path and os.path.exists(reference_image_path):
        b64 = _encode_image(reference_image_path)
        content_parts.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}})

    payload = {"model": IMAGE_MODEL, "input": [{"role": "user", "content": content_parts}], "max_output_tokens": 5000}
    resp = requests.post(RELAY_API, headers=headers, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()

    output_text = data.get("output", data.get("output_text", ""))
    if isinstance(output_text, str):
        if output_text.startswith("data:image"):
            return base64.b64decode(output_text.split(",", 1)[1])
        if output_text.startswith("http"):
            return _download_image(output_text)
    for item in data.get("output", []):
        if isinstance(item, dict):
            img_url = item.get("image_url") or item.get("url", "")
            if img_url.startswith("data:"):
                return base64.b64decode(img_url.split(",", 1)[1])
            if img_url.startswith("http"):
                return _download_image(img_url)
            content = item.get("content", "")
            if isinstance(content, str) and content.startswith("data:image"):
                return base64.b64decode(content.split(",", 1)[1])
    raise RuntimeError(f"Relay API: 无法提取图片: {json.dumps(data, ensure_ascii=False)[:200]}")


def generate_single_image(
    prompt: str,
    reference_image_path: Optional[str] = None,
    aspect_ratio: str = "16:9",
    resolution: str = "2k",
) -> bytes:
    """
    调用 gpt-image-2 生成单张图片。
    依次尝试 Chat API → Generate API → 中转站 Relay API，全部失败则抛异常。
    """
    errors = []
    for name, fn in [("Chat API", _gen_via_chat_api), ("Generate API", _gen_via_gen_api), ("Relay API", _gen_via_relay_api)]:
        try:
            return fn(prompt, aspect_ratio, resolution, reference_image_path)
        except Exception as e:
            errors.append(f"{name}: {e}")
            continue
    raise RuntimeError(f"所有 API 均失败: {'; '.join(str(e)[:100] for e in errors)}")



# 幻灯片尺寸常量
SLIDE_W = 1920
SLIDE_H = 1080


def _resize_to_slide(img: Image.Image, target_w=SLIDE_W, target_h=SLIDE_H) -> Image.Image:
    """将图片缩放到准确的幻灯片尺寸（1920x1080）"""
    return img.resize((target_w, target_h), Image.LANCZOS)


def overlay_logo(slide_img: Image.Image, logo_path: str) -> Image.Image:
    """在幻灯片右上角叠加 Logo，透明背景。Logo 宽 150px，距右 40px、距上 30px。"""
    if not logo_path or not os.path.exists(logo_path):
        return slide_img
    logo = Image.open(logo_path).convert("RGBA")
    logo_w = 150
    logo_h = int(logo.height * (logo_w / logo.width))
    logo = logo.resize((logo_w, logo_h), Image.LANCZOS)
    if slide_img.mode != "RGBA":
        slide_img = slide_img.convert("RGBA")
    slide_img.paste(logo, (SLIDE_W - logo_w - 40, 30), logo)
    return slide_img


def _slide_prompt(page: Dict, user_style: str = "") -> str:
    """为单张幻灯片构建 prompt"""
    ptype = page.get("type", "content")
    title = page.get("title", "")
    content = page.get("content", "")
    points = page.get("points", [])
    points_block = "\n".join(f"- {p}" for p in points) if points else ""
    s = f"\nStyle: {user_style}" if user_style else ""

    if ptype == "cover":
        return f"""A professional PPT cover slide, 16:9 widescreen, 1920x1080.
Center area: large bold main title. Below: subtitle.
Title: {title}
Subtitle: {content}{s}"""
    elif ptype == "toc":
        return f"""A professional PPT table of contents slide, 16:9 widescreen, 1920x1080.
Top: "目录" as title. Main area: list of items.
Title: {title}
{points_block if points_block else content}{s}"""
    elif ptype == "end":
        return f"""A professional PPT ending slide, 16:9 widescreen, 1920x1080.
Center: closing message. Below: summary line.
Title: {title}
Content: {content}{s}"""
    else:
        return f"""A professional PPT content slide, 16:9 widescreen, 1920x1080.
Top: slide title. Main area: bullet points, key content.
Title: {title}
Content: {content}
{points_block}{s}"""


def build_preview_prompt(
    title: str, subtitle: str, footer: str,
    pages: List[Dict], user_style: str = "",
) -> str:
    """预览模式：单次调用生成所有页面的长图"""
    s = f"\nStyle: {user_style}" if user_style else ""
    total = len(pages) + 1
    slides_desc = []
    slides_desc.append(f"Slide 1 (COVER):\nTitle: {title}\nSubtitle: {subtitle}")
    for i, p in enumerate(pages):
        t = p.get("type", "content")
        label = "END" if t == "end" else ("TOC" if t == "toc" else f"CONTENT {i+1}")
        pts = "\n".join(f"  - {x}" for x in p.get("points", [])) if p.get("points") else ""
        slides_desc.append(f"Slide {i+2} ({label}):\nTitle: {p.get('title','')}\nContent: {p.get('content','')}\n{pts}")
    return f"""Generate ONE single tall image of a PPT with {total} slides, 16:9 each, stacked top-to-bottom.
Total image: exactly 1920px wide x {1080*total}px tall.
Each slide exactly 1920x1080px, NO gaps.
Slides:
{chr(10).join(slides_desc)}
{s}"""


def generate_preview_image(
    title: str, subtitle: str, footer: str,
    pages: List[Dict], user_style: str = "", output_dir: str = "",
) -> str:
    """预览模式：单次 API 生成长图，返回图片路径"""
    prompt = build_preview_prompt(title, subtitle, footer, pages, user_style)
    img_data = generate_single_image(prompt, aspect_ratio="16:9", resolution="2k")
    path = os.path.join(output_dir, "preview.png")
    with open(path, "wb") as f:
        f.write(img_data)
    # 缩放到标准尺寸
    img = Image.open(path)
    img = _resize_to_slide(img, SLIDE_W, SLIDE_H * (len(pages) + 1))
    img.save(path)
    return path


def generate_ppt_images(
    title: str,
    subtitle: str,
    footer: str,
    pages: List[Dict],
    user_style: str = "",
    output_dir: Optional[str] = None,
    progress_callback=None,
) -> Dict:
    """
    每页单独调用 API 生成，保证每张精确 1920x1080。
    最后拼接为长图用于预览。
    progress_callback(current, total)：每生成一页回调一次。
    """
    if output_dir is None:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_dir = OUTPUT_DIR

    safe_title = re.sub(r'[\\/:*?"<>|]', '', title)[:30]
    session_dir = os.path.join(output_dir, f"{safe_title}_{int(time.time())}")
    os.makedirs(session_dir, exist_ok=True)

    all_pages = [{"type": "cover", "title": title, "content": subtitle}] + list(pages)
    total = len(all_pages)
    all_images = []
    generated_files = []

    for idx, page in enumerate(all_pages):
        prompt = _slide_prompt(page, user_style)
        img_data = generate_single_image(prompt)

        img = Image.open(BytesIO(img_data))
        img = _resize_to_slide(img)

        fname = f"slide_{idx+1:02d}.png"
        img.save(os.path.join(session_dir, fname))
        all_images.append(img)
        generated_files.append(fname)

        if progress_callback:
            progress_callback(idx + 1, total)

    # 拼接为长图用于前端预览
    canvas = Image.new("RGB", (SLIDE_W, SLIDE_H * total), (255, 255, 255))
    for i, img in enumerate(all_images):
        canvas.paste(img, (0, i * SLIDE_H))
    canvas.save(os.path.join(session_dir, "all_slides.png"))
    generated_files.append("all_slides.png")

    return {
        "output_dir": session_dir,
        "cover_path": os.path.join(session_dir, "slide_01.png"),
        "content_path": os.path.join(session_dir, "all_slides.png"),
        "page_count": total,
        "content_page_count": total - 1,
    }
    total_content = len(pages)
    if total_content > 0:
        content_prompt = build_content_prompt(footer, pages, user_style)
        content_data = generate_single_image(content_prompt, aspect_ratio="16:9", resolution="2k")
        content_path = os.path.join(session_dir, "content_slides.png")
        with open(content_path, "wb") as f:
            f.write(content_data)
        # 统一缩放到标准总尺寸
        content_img = Image.open(content_path)
        target_h = SLIDE_H * total_content
        content_img = content_img.resize((SLIDE_W, target_h), Image.LANCZOS)
        content_img.save(content_path)
    else:
        content_path = ""

    return {
        "output_dir": session_dir,
        "cover_path": cover_path,
        "content_path": content_path,
        "page_count": total_content + 1,  # +1 for cover
        "content_page_count": total_content,
    }


def split_long_image(image_path: str, output_dir: str, page_count: int) -> List[str]:
    """
    将长图先整体缩放到精确尺寸 1920 x (1080×page_count)，再等分。
    保证每张幻灯片尺寸和比例精确一致。
    """
    img = Image.open(image_path)
    w, h = img.size
    target_h = SLIDE_H * page_count
    img_resized = img.resize((SLIDE_W, target_h), Image.LANCZOS)

    os.makedirs(output_dir, exist_ok=True)
    filenames = []

    for i in range(page_count):
        top = i * SLIDE_H
        bottom = (i + 1) * SLIDE_H
        crop = img_resized.crop((0, top, SLIDE_W, bottom))
        fname = f"slide_{i+1:02d}.png"
        crop.save(os.path.join(output_dir, fname))
        filenames.append(fname)

    return filenames


def images_to_pptx(image_dir: str, image_files: List[str], output_path: str,
                   pages_data: Optional[List[Dict]] = None) -> str:
    """
    将幻灯片图片逐页插入 PPTX，每张图片铺满整页。
    可传入 pages_data（页面大纲列表）为每页添加演讲者备注。
    """
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide_width_emu = prs.slide_width
    slide_height_emu = prs.slide_height

    for i, fname in enumerate(sorted(image_files)):
        img_path = os.path.join(image_dir, fname)
        if not os.path.exists(img_path):
            continue

        slide_layout = prs.slide_layouts[6]  # blank layout
        slide = prs.slides.add_slide(slide_layout)

        slide.shapes.add_picture(
            img_path, 0, 0,
            width=slide_width_emu,
            height=slide_height_emu,
        )

        # 添加演讲者备注
        if pages_data and i < len(pages_data):
            page = pages_data[i]
            notes_parts = []
            if page.get("title"):
                notes_parts.append(f"标题：{page['title']}")
            if page.get("content"):
                notes_parts.append(f"内容：{page['content']}")
            if page.get("points"):
                notes_parts.append("要点：")
                for p in page["points"]:
                    notes_parts.append(f"  - {p}")
            if notes_parts:
                notes_slide = slide.notes_slide
                notes_slide.notes_text_frame.text = "\n".join(notes_parts)

    prs.save(output_path)
    return output_path
