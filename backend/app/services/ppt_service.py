"""
增强版 PPT 生成服务，融合 ppt-master 核心设计原则。
支持多布局：bullets / cards / process / two_column / timeline / quote
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from typing import Dict, List, Optional, Tuple
import json
import os
import math

# —— 设计常量 ——
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN_L = Inches(0.7)
MARGIN_R = Inches(0.7)
CONTENT_W = SLIDE_W - MARGIN_L - MARGIN_R
TITLE_BAR_H = Inches(1.0)

# 颜色
C_RED = RGBColor(0xCC, 0x00, 0x00)
C_GOLD = RGBColor(0xFF, 0xD7, 0x00)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_DARK = RGBColor(0x33, 0x33, 0x33)
C_BLUE = RGBColor(0x16, 0x77, 0xFF)
C_LIGHT_BG = RGBColor(0xF5, 0xF5, 0xF5)
C_GRAY = RGBColor(0x99, 0x99, 0x99)
C_LIGHT = RGBColor(0xE8, 0xE8, 0xE8)

COLOR_PALETTES = {
    "#CC0000": {"p": C_RED, "s": C_GOLD, "bg": C_RED, "a": C_WHITE},
    "#0072C6": {"p": RGBColor(0x00,0x72,0xC6), "s": C_WHITE, "bg": RGBColor(0x00,0x72,0xC6), "a": RGBColor(0xDE,0xEC,0xF9)},
    "#00B050": {"p": RGBColor(0x00,0xB0,0x50), "s": C_WHITE, "bg": RGBColor(0x00,0xB0,0x50), "a": RGBColor(0xE2,0xEF,0xDA)},
    "#ED7D31": {"p": RGBColor(0xED,0x7D,0x31), "s": C_WHITE, "bg": RGBColor(0xED,0x7D,0x31), "a": RGBColor(0xFD,0xE9,0xD6)},
    "#7030A0": {"p": RGBColor(0x70,0x30,0xA0), "s": C_WHITE, "bg": RGBColor(0x70,0x30,0xA0), "a": RGBColor(0xE4,0xD7,0xEF)},
    "#333333": {"p": C_DARK, "s": C_GOLD, "bg": C_DARK, "a": C_WHITE},
}

def _pal(theme_color: str) -> dict:
    if theme_color in COLOR_PALETTES:
        return COLOR_PALETTES[theme_color]
    try:
        h = theme_color.lstrip("#")
        return {"p": RGBColor(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)), "s": C_WHITE, "bg": RGBColor(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)), "a": C_WHITE}
    except:
        return COLOR_PALETTES["#CC0000"]

def _box(slide, l, t, w, h, text, size=Pt(16), color=C_DARK, bold=False, align=PP_ALIGN.LEFT, name=None):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.color.rgb = color
    p.font.bold = bold
    p.alignment = align
    if name:
        p.font.name = name
    return tb

def _rect(slide, l, t, w, h, fill=None):
    s = slide.shapes.add_shape(1, l, t, w, h)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    s.line.fill.background()
    return s

def _make_cover(slide, page, p):
    _rect(slide, 0, 0, SLIDE_W, SLIDE_H, p["bg"])
    t = page.get("title","")
    st = page.get("subtitle","")
    ex = page.get("content","")
    if t:
        sz = max(20, min(44, 44 - (len(t)-10)//5*2))
        _box(slide, Inches(1), Inches(2), Inches(11), Inches(1.5), t, Pt(sz), p["s"], bold=True, align=PP_ALIGN.CENTER)
    if st:
        _box(slide, Inches(1), Inches(3.8), Inches(11), Inches(0.8), st, Pt(22), C_WHITE, align=PP_ALIGN.CENTER)
    if ex:
        _box(slide, Inches(1), Inches(4.8), Inches(11), Inches(0.6), ex, Pt(14), RGBColor(0xFF,0xFF,0xCC), align=PP_ALIGN.CENTER)
    ln = slide.shapes.add_shape(1, Inches(3), Inches(6.2), Inches(7), Inches(0.04))
    ln.fill.solid(); ln.fill.fore_color.rgb = p["s"]; ln.line.fill.background()

def _make_catalog(slide, page, p):
    _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
    _box(slide, MARGIN_L, Inches(0.15), CONTENT_W, TITLE_BAR_H, page.get("title","目录"), Pt(28), C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    pts = page.get("points",[])
    for i, pt in enumerate(pts):
        y = Inches(1.5) + Inches(i * 1.0)
        c = slide.shapes.add_shape(9, Inches(1.2), y+Inches(0.05), Inches(0.5), Inches(0.5))
        c.fill.solid(); c.fill.fore_color.rgb = p["p"]; c.line.fill.background()
        tf = c.text_frame; tf.paragraphs[0].text = str(i+1); tf.paragraphs[0].font.size = Pt(14)
        tf.paragraphs[0].font.color.rgb = C_WHITE; tf.paragraphs[0].font.bold = True; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        _box(slide, Inches(2.0), y, Inches(9), Inches(0.5), pt, Pt(18), C_DARK)

def _make_section(slide, page, p):
    bg = p.get("a", C_BLUE)
    _rect(slide, 0, 0, SLIDE_W, SLIDE_H, bg)
    _box(slide, MARGIN_L, Inches(2.5), CONTENT_W, Inches(1), page.get("title",""), Pt(36), C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    if c := page.get("content",""):
        _box(slide, MARGIN_L, Inches(3.8), CONTENT_W, Inches(1), c, Pt(16), RGBColor(0xE0,0xE0,0xE0), align=PP_ALIGN.CENTER)

def _make_summary(slide, page, p):
    _rect(slide, 0, 0, SLIDE_W, SLIDE_H, p["bg"])
    _box(slide, MARGIN_L, Inches(2.0), CONTENT_W, Inches(1), page.get("title","总结"), Pt(36), p["s"], bold=True, align=PP_ALIGN.CENTER)
    if c := page.get("content",""):
        _box(slide, MARGIN_L, Inches(3.2), CONTENT_W, Inches(1.5), c, Pt(18), C_WHITE, align=PP_ALIGN.CENTER)
    for i, pt in enumerate(page.get("points",[])):
        _box(slide, MARGIN_L, Inches(4.5)+Inches(i*0.5), CONTENT_W, Inches(0.5), f"✦  {pt}", Pt(16), p["s"], align=PP_ALIGN.CENTER)

# —— 内容布局 ——

def _layout_bullets(slide, page, p, tmpl):
    """标题栏 + 核心观点 + 要点列表"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)
    top = Inches(1.3)
    if c := page.get("content",""):
        _box(slide, MARGIN_L, top, CONTENT_W, Inches(0.5), c, Pt(14), p["p"], bold=True)
        top += Inches(0.5)
    pts = page.get("points",[])
    use_two = len(pts) > 6
    cw = Inches(5.8) if use_two else CONTENT_W
    for j, pt in enumerate(pts):
        ci = j // 6 if use_two else 0
        ri = j % 6 if use_two else j
        x = MARGIN_L + ci * (cw + Inches(0.5))
        y = top + Inches(ri * 0.55)
        d = slide.shapes.add_shape(9, x, y+Inches(0.08), Inches(0.15), Inches(0.15))
        d.fill.solid(); d.fill.fore_color.rgb = p["p"]; d.line.fill.background()
        _box(slide, x+Inches(0.3), y, cw-Inches(0.3), Inches(0.5), pt, Pt(16), C_DARK)

def _layout_cards(slide, page, p, tmpl):
    """卡片列表 - 每个卡片带图标+标题+描述"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)

    items = page.get("items", [])
    cols = min(3, len(items))
    cw_emu = int(CONTENT_W / cols)
    gap = Inches(0.15)
    ch = Inches(3.5)
    y0 = Inches(1.8)
    cw = cw_emu - gap

    for i, item in enumerate(items):
        col = i % cols
        row = i // cols
        x = MARGIN_L + int(col * (cw_emu))
        y = y0 + Inches(row * 3.8)

        card = slide.shapes.add_shape(1, x, y, cw, ch)
        card.fill.solid(); card.fill.fore_color.rgb = C_LIGHT_BG; card.line.fill.background()

        icon = item.get("icon", "★")
        _box(slide, x+Inches(0.2), y+Inches(0.2), cw-Inches(0.4), Inches(0.6), icon, Pt(28), p["p"], bold=True, align=PP_ALIGN.CENTER)
        card_title = item.get("title", "")
        _box(slide, x+Inches(0.2), y+Inches(0.9), cw-Inches(0.4), Inches(0.5), card_title, Pt(16), p["p"], bold=True, align=PP_ALIGN.CENTER)
        desc = item.get("desc", "")
        _box(slide, x+Inches(0.2), y+Inches(1.5), cw-Inches(0.4), Inches(1.5), desc, Pt(12), C_DARK, align=PP_ALIGN.CENTER)

def _layout_process(slide, page, p, tmpl):
    """流程步骤 - 带箭头连接"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)

    steps = page.get("steps", [])
    n = len(steps)
    if n == 0:
        return

    if n <= 5:
        box_max = int(CONTENT_W * 0.35)
        box_w = min(box_max, Inches(2.5))
        gap_emu = int((CONTENT_W - box_w * n) / (n + 1))
        y = Inches(2.5)
        for i, step in enumerate(steps):
            x = MARGIN_L + int(gap_emu * (i + 1) + box_w * i)
            s = slide.shapes.add_shape(1, x, y, box_w, Inches(2.0))
            s.fill.solid(); s.fill.fore_color.rgb = p["a"] if i % 2 == 0 else p["p"]
            s.line.fill.background()
            # Number
            _box(slide, x, y+Inches(0.2), box_w, Inches(0.5),
                 str(i+1), Pt(24), C_WHITE if i%2==1 else p["p"], bold=True, align=PP_ALIGN.CENTER)
            # Text
            _box(slide, x+Inches(0.1), y+Inches(0.8), box_w-Inches(0.2), Inches(1.0),
                 step, Pt(13), C_WHITE if i%2==1 else C_DARK, align=PP_ALIGN.CENTER)
            # Arrow between steps
            if i < n - 1:
                ax = x + box_w + Inches(0.05)
                arr = slide.shapes.add_shape(17, ax, y+Inches(0.8), gap_emu-Inches(0.05), Inches(0.3))
                arr.fill.solid(); arr.fill.fore_color.rgb = p["p"]; arr.line.fill.background()
    else:
        # Vertical: stacked steps
        for i, step in enumerate(steps):
            y = Inches(1.5) + Inches(i * 0.9)
            num = slide.shapes.add_shape(9, MARGIN_L, y+Inches(0.1), Inches(0.4), Inches(0.4))
            num.fill.solid(); num.fill.fore_color.rgb = p["p"]; num.line.fill.background()
            tf = num.text_frame; tf.paragraphs[0].text = str(i+1)
            tf.paragraphs[0].font.size = Pt(12); tf.paragraphs[0].font.color.rgb = C_WHITE
            tf.paragraphs[0].font.bold = True; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
            _box(slide, MARGIN_L+Inches(0.6), y, CONTENT_W-Inches(0.6), Inches(0.5),
                 step, Pt(16), C_DARK)
            if i < n - 1:
                ln = slide.shapes.add_shape(1, MARGIN_L+Inches(0.18), y+Inches(0.55), Inches(0.04), Inches(0.3))
                ln.fill.solid(); ln.fill.fore_color.rgb = C_GRAY; ln.line.fill.background()

def _layout_two_column(slide, page, p, tmpl):
    """双栏对比"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)

    left = page.get("left", "")
    right = page.get("right", "")
    col_w = Inches(5.5)
    y = Inches(1.8)

    # Left column background
    _rect(slide, MARGIN_L, y, col_w, Inches(4.5), C_LIGHT_BG)
    # Left label
    _rect(slide, MARGIN_L, y, col_w, Inches(0.5), p["p"])
    _box(slide, MARGIN_L, y, col_w, Inches(0.5), page.get("left_title", ""), Pt(16), C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    _box(slide, MARGIN_L+Inches(0.2), y+Inches(0.6), col_w-Inches(0.4), Inches(3.5), left, Pt(14), C_DARK)

    # Right column
    rx = MARGIN_L + col_w + Inches(0.3)
    _rect(slide, rx, y, col_w, Inches(4.5), C_LIGHT_BG)
    _rect(slide, rx, y, col_w, Inches(0.5), p["s"] if p["s"] != C_WHITE else p["p"])
    _box(slide, rx, y, col_w, Inches(0.5), page.get("right_title", ""), Pt(16), C_WHITE if p["s"]==C_WHITE else C_DARK, bold=True, align=PP_ALIGN.CENTER)
    _box(slide, rx+Inches(0.2), y+Inches(0.6), col_w-Inches(0.4), Inches(3.5), right, Pt(14), C_DARK)

def _layout_timeline(slide, page, p, tmpl):
    """时间线"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)

    pts = page.get("points", [])
    # Vertical line
    lx = MARGIN_L + Inches(0.6)
    _rect(slide, lx, Inches(1.5), Inches(0.04), Inches(len(pts) * 1.1), C_GRAY)

    for i, pt in enumerate(pts):
        y = Inches(1.5) + Inches(i * 1.1)
        # Dot on timeline
        dot = slide.shapes.add_shape(9, lx-Inches(0.1), y+Inches(0.15), Inches(0.24), Inches(0.24))
        dot.fill.solid(); dot.fill.fore_color.rgb = p["p"]; dot.line.fill.background()
        _box(slide, MARGIN_L+Inches(1.0), y, CONTENT_W-Inches(1.0), Inches(0.8), pt, Pt(15), C_DARK)

def _layout_quote(slide, page, p, tmpl):
    """引用页"""
    if not tmpl:
        _rect(slide, 0, 0, SLIDE_W, TITLE_BAR_H, p["p"])
        _box(slide, MARGIN_L, Inches(0.1), CONTENT_W, TITLE_BAR_H, page.get("title",""), Pt(28), C_WHITE, bold=True)
    else:
        _box(slide, MARGIN_L, Inches(0.3), CONTENT_W, Inches(0.8), page.get("title",""), Pt(28), C_DARK, bold=True)

    q = page.get("content", "")
    if q:
        # Large quote text
        _box(slide, MARGIN_L+Inches(0.5), Inches(2.0), CONTENT_W-Inches(1.0), Inches(2.5),
             "“" + q + "”", Pt(24), p["p"], bold=False, align=PP_ALIGN.CENTER)
    if sub := page.get("subtitle", ""):
        _box(slide, MARGIN_L+Inches(0.5), Inches(4.5), CONTENT_W-Inches(1.0), Inches(0.6),
             sub, Pt(16), C_GRAY, align=PP_ALIGN.RIGHT)

# —— 主分发函数 ——

_LAYOUTS = {
    "bullets": _layout_bullets,
    "cards": _layout_cards,
    "process": _layout_process,
    "two_column": _layout_two_column,
    "timeline": _layout_timeline,
    "quote": _layout_quote,
}

def create_ppt_from_json(data: dict, output_path: str, template_path: str = None) -> str:
    p = _pal(data.get("theme_color", "#CC0000"))
    pages = data.get("pages", [])
    tmpl = template_path and os.path.exists(template_path)

    if tmpl:
        prs = Presentation(template_path)
        for sldId in list(prs.slides._sldIdLst):
            rId = sldId.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            prs.part.drop_rel(rId)
            prs.slides._sldIdLst.remove(sldId)
    else:
        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H

    layouts = prs.slide_layouts
    def gl(i):
        try: return layouts[i]
        except: return layouts[6]

    for page in pages:
        t = page.get("type", "content")
        layout = page.get("layout", "bullets")

        if t == "cover":
            slide = prs.slides.add_slide(gl(0))
            _make_cover(slide, page, p)
        elif t == "catalog":
            slide = prs.slides.add_slide(gl(1 if tmpl else 6))
            _make_catalog(slide, page, p)
        elif t == "section":
            slide = prs.slides.add_slide(gl(0))
            _make_section(slide, page, p)
        elif t == "summary":
            slide = prs.slides.add_slide(gl(0))
            _make_summary(slide, page, p)
        else:  # content
            slide = prs.slides.add_slide(gl(1 if tmpl else 6))
            func = _LAYOUTS.get(layout, _layout_bullets)
            func(slide, page, p, tmpl)

    prs.save(output_path)
    return output_path


def parse_ai_ppt_response(ai_response: str) -> Dict:
    try:
        s = ai_response.find("{")
        e = ai_response.rfind("}") + 1
        if s >= 0 and e > s:
            return json.loads(ai_response[s:e])
        return json.loads(ai_response)
    except:
        return {"title": "主题", "theme_color": "#CC0000", "pages": [
            {"type":"cover","title":"主题","subtitle":"","content":""},
            {"type":"content","layout":"bullets","title":"内容","content":"","points":[]},
            {"type":"summary","title":"谢谢","content":""}]}


def overlay_logo_on_pptx(pptx_path: str, logo_path: str) -> bool:
    """在 PPTX 每张幻灯片右上角叠加 Logo

    Logo 位置：右边缘 40px，上边缘 30px，宽度 150px（保持宽高比）
    """
    import shutil
    from pptx.util import Emu

    if not os.path.exists(pptx_path):
        return False
    if not logo_path or not os.path.exists(logo_path):
        return False

    prs = Presentation(pptx_path)
    slide_width_emu = prs.slide_width
    # 150px at 96dpi → EMU
    logo_w_emu = int(150 * 914400 / 96)
    margin_right = int(40 * 914400 / 96)
    margin_top = int(30 * 914400 / 96)
    left = slide_width_emu - logo_w_emu - margin_right

    added = 0
    for slide in prs.slides:
        try:
            slide.shapes.add_picture(logo_path, left, margin_top, width=logo_w_emu)
            added += 1
        except Exception as e:
            print(f"[logo] Failed on slide: {e}")
            continue

    if added == 0:
        return False

    temp_path = pptx_path + ".tmp"
    prs.save(temp_path)
    shutil.move(temp_path, pptx_path)
    print(f"[logo] Overlaid logo on {added} slides")
    return True
