"""SVG 验证器 - 检查 SVG 文件格式和质量"""

import re
import os
from xml.etree import ElementTree as ET
from typing import List, Tuple


def validate_svg_file(filepath: str) -> Tuple[bool, List[str]]:
    """验证单个 SVG 文件。

    Returns:
        (is_valid, warnings) - is_valid 表示是否可继续处理
        warnings 中的信息不阻断流程
    """
    warnings = []

    if not os.path.exists(filepath):
        return False, [f"文件不存在: {filepath}"]

    content = open(filepath, "r", encoding="utf-8").read()

    # 1. 检查 XML 格式
    try:
        root = ET.fromstring(content)
    except ET.ParseError as e:
        return False, [f"XML 解析错误: {e}"]

    # 2. 检查是否有 SVG 根元素
    tag = root.tag
    if "svg" not in tag.lower():
        warnings.append(f"根元素不是 <svg>，而是 <{tag}>")

    # 3. 检查 viewBox
    viewbox = root.get("viewBox")
    if not viewbox:
        warnings.append("缺少 viewBox 属性")
    else:
        parts = viewbox.split()
        if len(parts) == 4:
            w, h = float(parts[2]), float(parts[3])
            if w <= 0 or h <= 0:
                warnings.append(f"viewBox 尺寸无效: {viewbox}")
            if abs(w / h - 16 / 9) > 0.1:
                warnings.append(f"viewBox 宽高比不是 16:9: {viewbox}")

    # 4. 检查是否为空内容
    if not content.strip() or len(content.strip()) < 50:
        warnings.append("SVG 内容过短，可能为空")

    # 5. 检查禁止的元素
    banned = {"script", "foreignobject", "iframe", "image"}
    for banned_tag in banned:
        if content.lower().count(f"<{banned_tag}") > 0:
            warnings.append(f"包含禁止元素: <{banned_tag}>")

    # 6. 检查是否包含任何图形元素
    has_shapes = any(tag in content for tag in ["<path", "<rect", "<circle", "<ellipse", "<line", "<polygon", "<text"])
    if not has_shapes:
        warnings.append("未检测到任何图形元素，SVG 可能无效")

    # 7. 检查颜色值是否合理（避免纯黑 #000000 作为主色）
    color_count = len(re.findall(r'#[0-9a-fA-F]{6}', content))
    if color_count == 0:
        warnings.append("未检测到颜色值")

    is_valid = len([w for w in warnings if "XML 解析错误" in w or "文件不存在" in w]) == 0
    return is_valid, warnings


def validate_svg_directory(dirpath: str) -> List[Tuple[str, bool, List[str]]]:
    """批量验证目录下所有 SVG 文件"""
    results = []
    if not os.path.isdir(dirpath):
        return [(dirpath, False, ["目录不存在"])]

    for fname in sorted(os.listdir(dirpath)):
        if not fname.lower().endswith(".svg"):
            continue
        fpath = os.path.join(dirpath, fname)
        is_valid, warnings = validate_svg_file(fpath)
        results.append((fname, is_valid, warnings))

    return results


def print_validation_report(results: List[Tuple[str, bool, List[str]]]) -> None:
    """打印验证报告"""
    total = len(results)
    passed = sum(1 for _, valid, _ in results if valid)

    print(f"SVG 验证报告: {passed}/{total} 通过")
    for fname, is_valid, warnings in results:
        if is_valid and not warnings:
            print(f"  ✅ {fname}")
        elif is_valid and warnings:
            print(f"  ⚠️  {fname}")
            for w in warnings:
                print(f"      - {w}")
        else:
            print(f"  ❌ {fname}")
            for w in warnings:
                print(f"      - {w}")