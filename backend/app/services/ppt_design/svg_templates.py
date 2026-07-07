"""SVG 设计提示词生成器 - 基于配色方案和布局模板"""

from .color_schemes import get_color_scheme, classify_theme

PAGE_LAYOUTS = {
    "cover": """## 封面页设计
- 顶部：大号主标题（primary 色），居中或左对齐
- 副标题（如有）：中号字，secondary 色
- 底部：装饰性渐变条或几何图形
- 全屏背景使用 background 色，可加半透明装饰形状""",

    "toc": """## 目录页设计
- 标题"目录"使用 primary_dark 色
- 列表项使用 primary 色编号 + text_dark 色文字
- 每项前可加小图标装饰
- 左右分栏或垂直列表布局""",

    "content": """## 内容页设计
- 左上角：页面标题（primary_dark 色），左侧加装饰竖条（primary 色）
- 标题下方：正文内容，text_dark 色
- 要点列表：每项前加小图标或圆点装饰（accent 色）
- 底部：页码和/或脚注（text_muted 色）
- 可使用卡片风格（bg_card 背景 + 圆角 + 阴影）分组内容
- 需要展示流程/步骤时，使用箭头或连线图标""",

    "end": """## 结束页设计
- 居中布局：感谢语或号召语
- 使用 primary 色大字标题
- 底部显示组织名称和日期
- 背景可加渐变或装饰元素""",
}

FONTS = """## 字体规范
- 标题：黑体/微软雅黑, 粗体, 36-44pt 封面, 28-36pt 内容页标题
- 正文：微软雅黑/宋体, 18-24pt
- 要点：微软雅黑, 16-20pt
- 页脚/页码：微软雅黑, 10-12pt, text_muted 色
- 数字/英文：Arial 或微软雅黑"""

ICON_USAGE = """## 图标使用规范
- 使用 <use data-icon="chunk-filled/图标名"> 标签插入图标
- 图标命名参考：rocket(火箭), star(星星), heart(心形), flag(旗帜), book(书),
  users(人群), target(目标), lightbulb(灯泡), chart(图表), graph(趋势图),
  medal(奖牌), hand(手), globe(地球), clock(时钟), calendar(日历),
  check(勾选), arrow-right(右箭头), arrow-up(向上), settings(设置),
  home(首页), search(搜索), message(消息), bell(通知), shield(盾牌)
- 图标放置在标题左侧或要点前，大小 24-48px
- 图标颜色使用 primary 或 accent 色"""

COLOR_USAGE = """## 色彩使用规范
- 主色（primary）：标题、重要文字、装饰条、按钮
- 深主色（primary_dark）：强调文字、页眉
- 辅助色（secondary）：副标题、次要装饰、图标
- 强调色（accent）：重点标记、小图标、高亮
- 背景色（background）：幻灯片背景
- 卡片色（bg_card）：内容卡片背景
- 深色文字（text_dark）：正文内容
- 灰色文字（text_muted）：次要信息、页码、脚注
- 渐变色：从 gradient_start 到 gradient_end"""

DESIGN_PRINCIPLES = """## 通用设计原则
1. 每页有明确的视觉层级：标题 > 小标题 > 正文 > 辅助信息
2. 留白充足，边距一致（左右至少 80px，上下至少 60px）
3. 不使用纯白色背景色块 — 使用 bg_card 色做卡片背景
4. 合理使用图标增强可视化表达
5. 配色不超过 4 种（主色、辅助色、强调色、背景色）"""


def build_design_section(theme: str) -> str:
    """根据主题构建完整的设计提示词段落"""
    scheme = get_color_scheme(theme)
    category = classify_theme(theme)

    section = f"""## 设计风格与配色

配色方案：{scheme['name']}

### 颜色变量（严格使用以下值）
<design-tokens>
  --primary: {scheme['primary']}
  --primary-dark: {scheme['primary_dark']}
  --secondary: {scheme['secondary']}
  --accent: {scheme['accent']}
  --background: {scheme['background']}
  --bg-card: {scheme['bg_card']}
  --text-dark: {scheme['text_dark']}
  --text-muted: {scheme['text_muted']}
  --text-light: {scheme['text_light']}
  --gradient-start: {scheme['gradient_start']}
  --gradient-end: {scheme['gradient_end']}
  --deco-color: {scheme['deco_color']}
</design-tokens>

{COLOR_USAGE}

{FONTS}

{ICON_USAGE}

{DESIGN_PRINCIPLES}
"""

    return section


def build_svg_generation_prompt(
    theme: str,
    knowledge_context: str,
    requirements: str = "",
    outline_text: str = "",
    page_count: int = 8,
    template_design_spec: str = "",
    template_viewbox: str = "",
) -> str:
    """构建完整的 SVG 生成提示词"""
    design_section = build_design_section(theme)

    # Build layout instructions for each page type
    layout_section = "## 页面类型与布局规范\n"
    for ptype, desc in PAGE_LAYOUTS.items():
        layout_section += desc + "\n\n"

    # Template design spec injection
    template_section = ""
    if template_design_spec:
        template_section = f"""
## 模板设计规范（必须严格遵守）

以下为所选模板的完整设计规范，你必须严格遵循此规范中的颜色值、字体、页面尺寸和布局规则。

{template_design_spec}
"""
    viewbox_hint = ""
    if template_viewbox:
        viewbox_hint = f"\nviewBox: {template_viewbox}（每页 SVG 必须使用此 viewBox）"

    prompt = f"""## 设计令牌
{design_section}
{template_section}
## 知识库内容
{knowledge_context}

## 任务
主题：{theme}
页数：共 {page_count} 页
额外要求：{requirements if requirements else "无"}{viewbox_hint}

### 内容组织要求（重要）
1. **逻辑递进**：各页之间要有叙事线索，建议结构：背景/意义 → 核心内容 → 实践措施 → 总结号召
2. **每页结构**：核心观点（一句话总结该页主旨）+ 论述说明（2-3句展开）+ 要点提炼（2-4个关键点）
3. **重点突出**：关键数据、核心结论用醒目的视觉元素（大号字体、强调色块、图标）突出展示
4. **避免要点堆叠**：不要只是罗列 3-5 个要点，要有论述和展开，让每一页有实质内容
5. **内容深度**：每页 SVG 中文字内容要充实（不少于 80 字正文），确保信息量充足

{outline_text}"""

    return prompt