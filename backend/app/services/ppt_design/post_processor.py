"""SVG 后处理器 - 图标嵌入、圆角转路径、文字扁平化"""

import os
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from typing import List, Optional, Tuple

# 图标目录
ICONS_DIR = Path(__file__).parent / "icons"

# 各图标库的基础 viewBox 尺寸
ICON_BASE_SIZES = {
    "chunk-filled": 16,
    "tabler-filled": 24,
    "tabler-outline": 24,
    "phosphor-duotone": 256,
    "simple-icons": 24,
}

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


# ---------------------------------------------------------------------------
# 1. 图标嵌入
# ---------------------------------------------------------------------------

def _detect_icon_style(content: str) -> str:
    if 'stroke="currentColor"' in content and 'fill="none"' in content:
        return "stroke"
    return "fill"


def _get_viewbox_size(content: str) -> float:
    m = re.search(r'viewBox=["\']0 0 ([\d.]+)', content)
    return float(m.group(1)) if m else 0


def _extract_shape_elements(content: str) -> List[str]:
    shape_tags = ("path", "circle", "rect", "line", "polyline", "polygon", "ellipse")
    pattern = r"<(" + "|".join(shape_tags) + r')(\s[^>]*)?(?:/>|></\1>)'
    elements = []
    for tag, attrs in re.findall(pattern, content, re.DOTALL):
        attrs_clean = re.sub(r'\s*fill="(?:currentColor|#[0-9a-fA-F]{3,6}|none)"', "", attrs)
        attrs_clean = re.sub(r'\s*stroke="(?:currentColor|#[0-9a-fA-F]{3,6}|none)"', "", attrs_clean)
        attrs_clean = re.sub(r'\s*stroke-width="[^"]*"', "", attrs_clean)
        elements.append(f"<{tag}{attrs_clean}/>")
    return elements


def _resolve_icon_path(icon_name: str) -> Optional[Path]:
    lib_aliases = {"chunk": "chunk-filled"}
    if "/" in icon_name:
        lib, name = icon_name.split("/", 1)
        lib = lib_aliases.get(lib, lib)
        icon_path = ICONS_DIR / lib / f"{name}.svg"
    else:
        icon_path = ICONS_DIR / "chunk-filled" / f"{icon_name}.svg"
        if not icon_path.exists():
            icon_path = ICONS_DIR / f"{icon_name}.svg"
    return icon_path if icon_path.exists() else None


def _get_icon_base_size(icon_name: str) -> int:
    lib = icon_name.split("/")[0] if "/" in icon_name else "chunk-filled"
    return ICON_BASE_SIZES.get(lib, 24)


def _parse_use_attrs(use_str: str) -> dict:
    attrs = {}
    m = re.search(r'data-icon="([^"]+)"', use_str)
    if m:
        attrs["icon"] = m.group(1)
    for attr in ["x", "y", "width", "height"]:
        m = re.search(rf'{attr}="([^"]+)"', use_str)
        if m:
            attrs[attr] = float(m.group(1))
    m = re.search(r'fill="([^"]+)"', use_str)
    if m:
        attrs["fill"] = m.group(1)
    m = re.search(r'stroke-width="([^"]+)"', use_str)
    if m:
        attrs["stroke-width"] = m.group(1)
    return attrs


def _generate_icon_group(attrs: dict, elements: List[str], style: str, base_size: float) -> str:
    x = attrs.get("x", 0)
    y = attrs.get("y", 0)
    width = attrs.get("width", base_size)
    height = attrs.get("height", base_size)
    color = attrs.get("fill", "#000000")
    icon_name = attrs.get("icon", "unknown")

    sx = width / base_size
    sy = height / base_size
    transform = f"translate({x}, {y})"
    if abs(sx - 1) > 1e-6 or abs(sy - 1) > 1e-6:
        transform += f" scale({sx}, {sy})"

    elements_str = "\n    ".join(elements)
    if style == "stroke":
        sw = attrs.get("stroke-width", "2")
        color_attrs = f'fill="none" stroke="{color}" stroke-width="{sw}"'
    else:
        color_attrs = f'fill="{color}"'

    return f'<g transform="{transform}" {color_attrs}>\n    {elements_str}\n  </g>'


def embed_icons_in_svg(svg_content: str, icons_dir: Optional[Path] = None) -> Tuple[str, int]:
    """替换 SVG 中的 <use data-icon="..."> 为实际图标路径。

    Returns:
        (处理后的内容, 替换数量)
    """
    global ICONS_DIR
    if icons_dir:
        ICONS_DIR = icons_dir

    pattern = r'<use\s+[^>]*data-icon="[^"]*"[^>]*/>'
    matches = list(re.finditer(pattern, svg_content))
    if not matches:
        return svg_content, 0

    replaced = 0
    result = svg_content
    for match in reversed(matches):
        use_str = match.group(0)
        attrs = _parse_use_attrs(use_str)
        icon_name = attrs.get("icon")
        if not icon_name:
            continue

        icon_path = _resolve_icon_path(str(icon_name))
        if not icon_path:
            continue

        raw = icon_path.read_text(encoding="utf-8")
        style = _detect_icon_style(raw)
        base_size = _get_viewbox_size(raw) or _get_icon_base_size(str(icon_name))
        elements = _extract_shape_elements(raw)
        if not elements:
            continue

        replacement = _generate_icon_group(attrs, elements, style, base_size)
        result = result[: match.start()] + replacement + result[match.end() :]
        replaced += 1

    return result, replaced


# ---------------------------------------------------------------------------
# 2. 圆角矩形转路径
# ---------------------------------------------------------------------------

def _parse_float(val: Optional[str], default: float = 0.0) -> float:
    if not val:
        return default
    try:
        return float(re.sub(r"(px|pt|em|%|rem)$", "", val.strip()))
    except ValueError:
        return default


def _rect_to_path(x: float, y: float, w: float, h: float, rx: float, ry: float) -> str:
    rx = min(rx, w / 2)
    ry = min(ry, h / 2)
    x1 = x + rx
    x2 = x + w - rx
    y1 = y + ry
    y2 = y + h - ry
    path = (
        f"M{x1},{y} "
        f"H{x2} "
        f"A{rx},{ry} 0 0 1 {x + w},{y1} "
        f"V{y2} "
        f"A{rx},{ry} 0 0 1 {x2},{y + h} "
        f"H{x1} "
        f"A{rx},{ry} 0 0 1 {x},{y2} "
        f"V{y1} "
        f"A{rx},{ry} 0 0 1 {x1},{y} Z"
    )
    return re.sub(r"\.0+(?=\s|,|[A-Za-z]|$)", "", path)


def rect_to_path_in_svg(svg_content: str) -> Tuple[str, int]:
    """将 <rect> 元素的 rx/ry 圆角转换为等价的 <path> 元素。

    Returns:
        (处理后的内容, 转换数量)
    """
    count = 0

    xml_decl = ""
    if svg_content.strip().startswith("<?xml"):
        m = re.match(r"(<\?xml[^?]*\?>)", svg_content)
        if m:
            xml_decl = m.group(1)

    try:
        root = ET.fromstring(svg_content)
    except ET.ParseError:
        return svg_content, 0

    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""

    def process(elem):
        nonlocal count
        tag_name = elem.tag.split("}")[1] if "}" in elem.tag else elem.tag
        if tag_name == "rect":
            rx = _parse_float(elem.get("rx"))
            ry = _parse_float(elem.get("ry"))
            if rx == 0 and ry > 0:
                rx = ry
            elif ry == 0 and rx > 0:
                ry = rx
            if rx > 0 or ry > 0:
                x = _parse_float(elem.get("x"))
                y = _parse_float(elem.get("y"))
                w = _parse_float(elem.get("width"))
                h = _parse_float(elem.get("height"))
                if w > 0 and h > 0:
                    d = _rect_to_path(x, y, w, h, rx, ry)
                    for attr in ("x", "y", "width", "height", "rx", "ry"):
                        elem.attrib.pop(attr, None)
                    elem.tag = ns + "path" if ns else "path"
                    elem.set("d", d)
                    count += 1
        for child in list(elem):
            process(child)

    process(root)
    result = ET.tostring(root, encoding="unicode")
    if xml_decl:
        result = xml_decl + "\n" + result
    return result, count


# ---------------------------------------------------------------------------
# 3. 文字扁平化（简化版 - 只处理基本的 tspan 到独立 text）
# ---------------------------------------------------------------------------

def _collect_text(el: ET.Element) -> str:
    return "".join(el.itertext())


TEXT_STYLE_ATTRS = {
    "font-family", "font-size", "font-weight", "font-style",
    "text-anchor", "fill", "fill-opacity", "opacity",
    "letter-spacing", "text-decoration", "dominant-baseline",
}


def flatten_tspan_in_svg(svg_content: str) -> Tuple[str, bool]:
    """简化版 tspan 扁平化：移除冗余 tspan 包装，合并到父 text 元素。

    Returns:
        (处理后的内容, 是否有变更)
    """
    xml_decl = ""
    if svg_content.strip().startswith("<?xml"):
        m = re.match(r"(<\?xml[^?]*\?>)", svg_content)
        if m:
            xml_decl = m.group(1) + "\n"

    try:
        root = ET.fromstring(svg_content)
    except ET.ParseError:
        return svg_content, False

    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""

    changed = False

    def is_svg_tag(el, name):
        return el.tag == (ns + name if ns else name)

    # Collect text elements with tspan children
    candidates = []
    for el in root.iter():
        if is_svg_tag(el, "text"):
            if any(is_svg_tag(c, "tspan") for c in list(el)):
                candidates.append(el)

    for text_el in candidates:
        tspans = [c for c in list(text_el) if is_svg_tag(c, "tspan")]
        if not tspans:
            continue

        # Simple case: single tspan with no special positioning → merge into parent
        has_pos = any(c.get("x") or c.get("y") or c.get("dy") for c in tspans)
        if has_pos:
            continue

        # Merge first tspan's content into parent text
        text_el.text = (text_el.text or "") + tspans[0].text if tspans[0].text else text_el.text
        # Copy style from tspan
        for attr in TEXT_STYLE_ATTRS:
            val = tspans[0].get(attr)
            if val is not None:
                text_el.set(attr, val)

        # Handle remaining tspans as separate text elements or append as newlines
        for tspan in tspans:
            text_el.remove(tspan)

        changed = True

    result = ET.tostring(root, encoding="unicode")
    if xml_decl:
        result = xml_decl + result
    return result, changed


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------

def post_process_svg_file(filepath: str, icons_dir: Optional[Path] = None) -> Tuple[bool, List[str]]:
    """对单个 SVG 文件执行所有后处理步骤。

    Args:
        filepath: SVG 文件路径
        icons_dir: 图标目录路径（默认使用内置图标库）

    Returns:
        (success, messages)
    """
    messages = []

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        return False, [f"读取文件失败: {e}"]

    original = content

    # Step 1: Embed icons
    content, icon_count = embed_icons_in_svg(content, icons_dir)
    if icon_count > 0:
        messages.append(f"嵌入 {icon_count} 个图标")
    else:
        messages.append("未发现图标占位符")

    # Step 2: Convert rounded rects to paths
    content, rect_count = rect_to_path_in_svg(content)
    if rect_count > 0:
        messages.append(f"转换 {rect_count} 个圆角矩形为路径")

    # Step 3: Flatten tspans
    content, flattened = flatten_tspan_in_svg(content)
    if flattened:
        messages.append("已扁平化 tspan 文字")

    # Write if changed
    if content != original:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        messages.append("已写入文件")
        return True, messages

    messages.append("无需修改")
    return True, messages


def post_process_svg_directory(dirpath: str, icons_dir: Optional[Path] = None) -> List[Tuple[str, bool, List[str]]]:
    """批量处理后目录下所有 SVG 文件"""
    results = []
    for fname in sorted(os.listdir(dirpath)):
        if not fname.lower().endswith(".svg"):
            continue
        fpath = os.path.join(dirpath, fname)
        success, msgs = post_process_svg_file(fpath, icons_dir)
        results.append((fname, success, msgs))
    return results