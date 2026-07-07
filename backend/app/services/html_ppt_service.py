"""
HTML → PPTX 转换引擎
将含内联 CSS 的 HTML 逐元素映射到 python-pptx 原生对象
"""
import re
from html.parser import HTMLParser
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from typing import List, Dict, Optional, Tuple

# —— 尺寸常量 ——
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN_L = Inches(0.6)
MARGIN_R = Inches(0.6)
MARGIN_T = Inches(0.4)
CONTENT_W = SLIDE_W - MARGIN_L - MARGIN_R


class Style:
    """解析内联 style 字符串"""
    def __init__(self, style_str: str = ""):
        self.color: str = ""
        self.bg: str = ""
        self.font_size: int = 16  # pt
        self.bold: bool = False
        self.italic: bool = False
        self.align: str = "left"
        self.width: str = ""
        self.margin_top: int = 0
        self.margin_bottom: int = 6
        self.padding: int = 0
        if style_str:
            self._parse(style_str)

    def _parse(self, s: str):
        for rule in s.split(";"):
            rule = rule.strip()
            if not rule:
                continue
            parts = rule.split(":", 1)
            if len(parts) != 2:
                continue
            k, v = parts[0].strip(), parts[1].strip()
            if k == "color":
                self.color = v
            elif k == "background-color":
                self.bg = v
            elif k == "font-size":
                m = re.search(r"(\d+)", v)
                if m:
                    self.font_size = int(m.group(1))
            elif k == "font-weight" and v == "bold":
                self.bold = True
            elif k == "font-style" and v == "italic":
                self.italic = True
            elif k == "text-align":
                self.align = v
            elif k == "margin-top":
                m = re.search(r"(\d+)", v)
                if m:
                    self.margin_top = int(m.group(1))
            elif k == "padding":
                m = re.search(r"(\d+)", v)
                if m:
                    self.padding = int(m.group(1))

    def merge(self, parent: "Style") -> "Style":
        """继承父样式"""
        s = Style()
        s.color = self.color or parent.color
        s.bg = self.bg or parent.bg
        s.font_size = self.font_size if self.font_size != 16 else parent.font_size
        s.bold = self.bold or parent.bold
        s.italic = self.italic or parent.italic
        s.align = self.align if self.align != "left" else parent.align
        return s

    def to_pptx_color(self, default=RGBColor(0x33, 0x33, 0x33)):
        if not self.color:
            return default
        try:
            h = self.color.lstrip("#")
            return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        except:
            return default

    def to_pptx_bg(self, default=None):
        if not self.bg:
            return default
        try:
            h = self.bg.lstrip("#")
            return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        except:
            return default

    @staticmethod
    def align_from_str(a: str) -> int:
        return {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(a, PP_ALIGN.LEFT)


class Node:
    """HTML 解析树节点"""
    def __init__(self, tag: str = "", attrs: Dict = None, parent: "Node" = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: List["Node"] = []
        self.text = ""
        self.parent = parent
        self.style = Style(self.attrs.get("style", ""))

    def __repr__(self):
        if self.tag:
            return f"<{self.tag}>[{len(self.children)}c]"
        return f"text:{self.text[:30]}"


class HTML2PPTXParser(HTMLParser):
    """解析 HTML → Node 树"""
    def __init__(self):
        super().__init__()
        self.root = Node("root")
        self.stack = [self.root]
        self.skip_tags = {"html", "body", "head", "meta"}

    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.stack.append(Node(tag, dict(attrs), self.stack[-1]))
            return
        node = Node(tag, dict(attrs), self.stack[-1])
        self.stack[-1].children.append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        if tag in self.skip_tags:
            if self.stack[-1].tag == tag:
                self.stack.pop()
            return
        if self.stack[-1].tag == tag:
            self.stack.pop()

    def handle_data(self, data):
        data = data.strip()
        if not data:
            return
        node = Node("", parent=self.stack[-1])
        node.text = data
        self.stack[-1].children.append(node)


def _parse_html(html: str) -> Node:
    p = HTML2PPTXParser()
    p.feed(html)
    return p.root


# —— 渲染引擎 ——

class PPTXRenderer:
    """将 Node 树渲染到 PPTX slide"""

    def __init__(self, slide, slide_w, slide_h):
        self.slide = slide
        self.slide_w = slide_w
        self.slide_h = slide_h
        self.y = MARGIN_T
        self.x = MARGIN_L
        self.w = slide_w - MARGIN_L - MARGIN_R
        self.default_style = Style()
        self.default_style.font_size = 18

    def render(self, node: Node, parent_style: Style = None):
        ps = parent_style or self.default_style
        for child in node.children:
            self._render_node(child, ps)

    def _render_node(self, node: Node, ps: Style):
        s = node.style.merge(ps)

        if node.tag == "":
            # 纯文本
            self._add_text(node.text, s)
        elif node.tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            sizes = {"h1": 36, "h2": 28, "h3": 22, "h4": 18, "h5": 16, "h6": 14}
            s.font_size = sizes.get(node.tag, 18)
            s.bold = True
            self.y += Inches(0.1)
            if node.children:
                texts = []
                for c in node.children:
                    if c.tag == "":
                        texts.append(c.text)
                    else:
                        self._render_node(c, s)
                self._add_text("".join(texts), s)
            self.y += Inches(0.05)
        elif node.tag == "p":
            if node.children:
                texts = []
                for c in node.children:
                    if c.tag == "":
                        texts.append(c.text)
                    else:
                        self._render_node(c, s)
                self._add_text("".join(texts), s)
            self.y += Inches(0.05)
        elif node.tag in ("ul", "ol"):
            tag_map = {"ul": "✦", "ol": "①"}
            for i, li in enumerate(node.children):
                if li.tag == "li":
                    pfx = "➤" if tag_map[node.tag] == "✦" else f"({i+1})"
                    text = ""
                    for c in li.children:
                        if c.tag == "":
                            text += c.text
                        else:
                            self._render_node(c, s)
                    self._add_text(f"{pfx}  {text}", s)
                    self.y += Inches(0.03)
        elif node.tag == "li":
            # handled by ul/ol
            pass
        elif node.tag == "div":
            if s.bg:
                # Background block
                text_h = self._estimate_block_height(node, s)
                self._add_bg(s.bg, self.x, self.y, self.w, Inches(text_h))
            self.y += Inches(s.margin_top * 0.02)
            self._render_children(node, s)
        elif node.tag == "table":
            self._render_table(node, s)
        elif node.tag in ("tr", "td", "th"):
            # handled by table
            pass
        elif node.tag == "img":
            # Image (placeholder for now)
            pass
        elif node.tag == "hr":
            # Horizontal rule
            self.y += Inches(0.1)
            ln = self.slide.shapes.add_shape(1, self.x, self.y, self.w, Inches(0.02))
            ln.fill.solid()
            ln.fill.fore_color.rgb = RGBColor(0xCC, 0xCC, 0xCC)
            ln.line.fill.background()
            self.y += Inches(0.15)
        elif node.tag == "blockquote":
            self.y += Inches(0.1)
            # Left accent bar
            bar = self.slide.shapes.add_shape(1, self.x, self.y, Inches(0.06), Inches(0.6))
            bar.fill.solid()
            bar.fill.fore_color.rgb = RGBColor(0xCC, 0x00, 0x00)
            bar.line.fill.background()
            old_x = self.x
            self.x += Inches(0.2)
            self._render_children(node, s)
            self.x = old_x
            self.y += Inches(0.1)
        elif node.tag == "span":
            texts = [c.text for c in node.children if c.tag == ""]
            if texts:
                self._add_text("".join(texts), s)
            else:
                self._render_children(node, s)
        elif node.tag == "strong":
            s.bold = True
            self._render_children(node, s)
        elif node.tag == "em":
            s.italic = True
            self._render_children(node, s)
        elif node.tag == "br":
            self.y += Inches(0.15)
        else:
            self._render_children(node, s)

    def _render_children(self, node: Node, s: Style):
        for c in node.children:
            self._render_node(c, s)

    def _estimate_block_height(self, node: Node, s: Style) -> float:
        """估算元素高度（inches）"""
        lines = 0
        for c in node.children:
            if c.tag == "":
                lines += max(1, len(c.text) // 40 + 1)
            elif c.tag in ("p", "h1", "h2", "h3"):
                lines += 1.5
            elif c.tag == "li":
                lines += 1
            elif c.tag in ("ul", "ol"):
                lines += len(c.children) * 0.5
        return max(0.5, lines * 0.35)

    def _add_text(self, text: str, s: Style):
        """添加文本框"""
        text = text.strip()
        if not text:
            return
        lines = max(1, len(text) // 50 + 1)
        h = Inches(lines * 0.35 + 0.1)
        tb = self.slide.shapes.add_textbox(self.x, self.y, self.w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(s.font_size)
        p.font.color.rgb = s.to_pptx_color()
        p.font.bold = s.bold
        p.font.italic = s.italic
        p.alignment = Style.align_from_str(s.align)
        self.y += h

    def _add_bg(self, color: str, x, y, w, h):
        """添加背景色块"""
        bg_color = Style(color).to_pptx_bg()
        if bg_color:
            rect = self.slide.shapes.add_shape(1, x, y, w, h)
            rect.fill.solid()
            rect.fill.fore_color.rgb = bg_color
            rect.line.fill.background()

    def _render_table(self, node: Node, ps: Style):
        """渲染 HTML table → PPTX Table"""
        import copy
        rows_data = []
        for tr in node.children:
            if tr.tag == "tr":
                row_cells = []
                for td in tr.children:
                    if td.tag in ("td", "th"):
                        text = ""
                        for c in td.children:
                            if c.tag == "":
                                text += c.text
                            else:
                                self._render_node(c, ps)
                        style = td.style.merge(ps)
                        row_cells.append((text, style))
                if row_cells:
                    rows_data.append(row_cells)

        if not rows_data:
            return

        cols = max(len(r) for r in rows_data)
        rows = len(rows_data)
        tbl_w = self.w
        col_w = int(tbl_w / cols)
        row_h = Inches(0.4)
        tbl_h = int(row_h * rows)

        try:
            table_shape = self.slide.shapes.add_table(rows, cols, self.x, self.y, tbl_w, tbl_h)
            table = table_shape.table

            for ri, row_cells in enumerate(rows_data):
                for ci in range(cols):
                    cell = table.cell(ri, ci)
                    text = row_cells[ci][0] if ci < len(row_cells) else ""
                    cell.text = text
                    style = row_cells[ci][1] if ci < len(row_cells) else ps
                    for paragraph in cell.text_frame.paragraphs:
                        paragraph.font.size = Pt(style.font_size)
                        paragraph.font.color.rgb = style.to_pptx_color()
                        if style.bold or ri == 0:
                            paragraph.font.bold = True

                    # Header row with background
                    cell_bg = style.to_pptx_bg()
                    if ri == 0 and not cell_bg:
                        cell_bg = RGBColor(0xCC, 0x00, 0x00)
                    if ri > 0 and not cell_bg and ri % 2 == 1:
                        cell_bg = RGBColor(0xF5, 0xF5, 0xF5)
                    if cell_bg:
                        from pptx.oxml.ns import qn
                        tcPr = cell._tc.get_or_add_tcPr()
                        solidFill = tcPr.makeelement(qn('a:solidFill'), {})
                        srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': f'{cell_bg.red:02X}{cell_bg.green:02X}{cell_bg.blue:02X}'})
                        solidFill.append(srgbClr)
                        tcPr.append(solidFill)

            self.y += tbl_h + Inches(0.15)
        except Exception:
            # Fallback: render as text
            for ri, row_cells in enumerate(rows_data):
                parts = [" | ".join(c[0] for c in row_cells)]
                self._add_text(" | ".join(c[0] for c in row_cells), ps)


def html_to_pptx(html_content: str, output_path: str, theme_color: str = "#CC0000") -> str:
    """
    将 HTML 内容转换为 PPTX 文件。
    支持 h1-h6, p, ul/ol/li, div, table, blockquote, span, strong, em, br
    """
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # 按 <hr class="slide"> 或 <!-- slide --> 分页
    slides_html = re.split(r'<hr[^>]*class="slide"[^>]*>|<!--\s*slide\s*-->', html_content)

    for page_html in slides_html:
        page_html = page_html.strip()
        if not page_html:
            continue

        layout = prs.slide_layouts[6]  # blank
        slide = prs.slides.add_slide(layout)

        tree = _parse_html(page_html)
        renderer = PPTXRenderer(slide, SLIDE_W, SLIDE_H)
        renderer.render(tree)

    if len(prs.slides) == 0:
        # No slides found, create one
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)
        tree = _parse_html(html_content)
        renderer = PPTXRenderer(slide, SLIDE_W, SLIDE_H)
        renderer.render(tree)

    prs.save(output_path)
    return output_path
