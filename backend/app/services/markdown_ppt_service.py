"""
Markdown → PPTX 转换服务。
类似 Dify Markdown to PPTX Converter 插件的逻辑。
"""
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


THEME_RED = RGBColor(0xCC, 0x00, 0x00)
THEME_GOLD = RGBColor(0xFF, 0xD7, 0x00)
THEME_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
THEME_DARK = RGBColor(0x33, 0x33, 0x33)


def markdown_to_pptx(markdown_text: str, output_path: str) -> str:
    """将 Markdown 文本转换为 PPTX 文件"""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    lines = markdown_text.strip().split("\n")
    slides_data = []  # [(title, content_lines, type)]
    current_title = ""
    current_type = "content"
    current_content = []
    first_line = True

    for line in lines:
        stripped = line.strip()

        # 一级标题 → 封面
        if stripped.startswith("# ") and not stripped.startswith("## "):
            if current_title or current_content:
                slides_data.append((current_title, list(current_content), current_type))
                current_content = []
            current_title = stripped[2:].strip()
            current_type = "cover" if first_line else "section"
            first_line = False

        # 二级标题 → 新幻灯片
        elif stripped.startswith("## "):
            if current_title or current_content:
                slides_data.append((current_title, list(current_content), current_type))
                current_content = []
            current_title = stripped[3:].strip()
            current_type = "content"

        # 三级标题 → 内容中的小标题
        elif stripped.startswith("### "):
            if stripped[4:].strip():
                current_content.append(("subtitle", stripped[4:].strip()))

        # 无序列表
        elif stripped.startswith("- ") or stripped.startswith("* "):
            text = re.sub(r'^[-*]\s+', '', stripped)
            # 检查是否有加粗标记 **text**
            parts = re.split(r'(\*\*.*?\*\*)', text)
            current_content.append(("bullet", text))

        # 有序列表
        elif re.match(r'^\d+[\.\)]\s', stripped):
            text = re.sub(r'^\d+[\.\)]\s+', '', stripped)
            current_content.append(("bullet", text))

        # 水平线 → 结束页标记
        elif stripped in ("---", "***", "___"):
            if current_title or current_content:
                slides_data.append((current_title, list(current_content), current_type))
                current_content = []
            current_title = ""
            current_type = "end"

        # 普通文本
        elif stripped and not stripped.startswith("```"):
            current_content.append(("text", stripped))

    # 最后一页
    if current_title or current_content:
        slides_data.append((current_title, list(current_content), current_type))

    # 生成幻灯片
    for idx, (title, content_list, page_type) in enumerate(slides_data):
        slide = prs.slides.add_slide(blank_layout)

        if page_type == "cover":
            # 红色背景封面
            fill = slide.background.fill
            fill.solid()
            fill.fore_color.rgb = THEME_RED

            txb = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(11), Inches(1.5))
            tf = txb.text_frame
            tf.paragraphs[0].text = title
            tf.paragraphs[0].font.size = Pt(44)
            tf.paragraphs[0].font.color.rgb = THEME_GOLD
            tf.paragraphs[0].font.bold = True
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

            # 封面副标题
            for ctype, ctext in content_list[:2]:
                txb2 = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(11), Inches(1))
                tf2 = txb2.text_frame
                tf2.paragraphs[0].text = ctext
                tf2.paragraphs[0].font.size = Pt(20)
                tf2.paragraphs[0].font.color.rgb = THEME_WHITE
                tf2.paragraphs[0].alignment = PP_ALIGN.CENTER

        elif page_type == "end":
            # 结束页
            fill = slide.background.fill
            fill.solid()
            fill.fore_color.rgb = THEME_RED
            txb = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1))
            tf = txb.text_frame
            tf.paragraphs[0].text = title or "谢谢"
            tf.paragraphs[0].font.size = Pt(40)
            tf.paragraphs[0].font.color.rgb = THEME_GOLD
            tf.paragraphs[0].font.bold = True
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        else:
            # 内容页：红色标题栏
            bar = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(1.0))
            bar.fill.solid()
            bar.fill.fore_color.rgb = THEME_RED
            bar.line.fill.background()
            tf = bar.text_frame
            tf.paragraphs[0].text = title
            tf.paragraphs[0].font.size = Pt(28)
            tf.paragraphs[0].font.color.rgb = THEME_WHITE
            tf.paragraphs[0].font.bold = True
            tf.margin_left = Inches(0.5)

            # 内容区域
            body = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(12), Inches(5.5))
            btf = body.text_frame
            btf.word_wrap = True
            first_para = True

            for ctype, ctext in content_list:
                if ctype == "subtitle":
                    p = btf.add_paragraph() if not first_para else btf.paragraphs[0]
                    p.text = ctext
                    p.font.size = Pt(20)
                    p.font.bold = True
                    p.font.color.rgb = THEME_DARK
                    p.space_before = Pt(8)
                    p.space_after = Pt(4)
                elif ctype == "bullet":
                    p = btf.add_paragraph() if not first_para else btf.paragraphs[0]
                    p.text = f"• {ctext}"
                    p.font.size = Pt(16)
                    p.font.color.rgb = THEME_DARK
                    p.space_before = Pt(4)
                    p.space_after = Pt(4)
                elif ctype == "text":
                    p = btf.add_paragraph() if not first_para else btf.paragraphs[0]
                    p.text = ctext
                    p.font.size = Pt(16)
                    p.font.color.rgb = THEME_DARK
                    p.space_after = Pt(8)
                first_para = False

    prs.save(output_path)
    return output_path
