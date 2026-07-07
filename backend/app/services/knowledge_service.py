from app.core.config import settings
from typing import List, Optional
import json

# Simple in-memory document store for RAG context
_document_cache = {}


def build_knowledge_context(documents: List[dict]) -> str:
    """将知识库文档构建为 AI 上下文"""
    sections = []
    for i, doc in enumerate(documents[:10], 1):
        sections.append(f"[文档{i}] 标题: {doc.get('title', '')}")
        sections.append(f"内容: {doc.get('content', '')[:2000]}")
        if doc.get('summary'):
            sections.append(f"摘要: {doc['summary']}")
        sections.append("---")
    return "\n".join(sections)


def create_rag_prompt(query: str, knowledge_context: str) -> str:
    return f"""你是一名高校团支部的 AI 助手，请基于以下知识库材料回答用户的问题。

## 知识库材料
{knowledge_context}

## 用户问题
{query}

## 要求
1. 仅基于知识库材料回答，不要编造信息
2. 如果知识库中没有相关信息，请明确说明
3. 回答要条理清晰、简洁专业
4. 可适当引用材料中的具体内容"""


def create_ppt_prompt(theme: str, knowledge_context: str, requirements: str = "", page_count: int = 8) -> str:
    """创建 PPT 生成 Prompt（JSON 格式，用于图片 PPT）"""
    return f"""你是一名高校团支部的宣传委员，请基于以下知识库材料和活动主题，生成一份主题团日活动 PPT 的详细内容。

## 知识库材料
{knowledge_context}

## 活动主题
{theme}

## 额外要求
{requirements if requirements else "无"}

## 输出格式要求（严格按以下 JSON 格式输出）
{{
    "title": "PPT标题",
    "subtitle": "副标题",
    "pages": [
        {{
            "type": "cover",
            "title": "封面标题",
            "content": "封面副标题或说明"
        }},
        {{
            "type": "toc",
            "title": "目录",
            "content": "1. 内容一\\n2. 内容二\\n3. 内容三\\n4. 内容四"
        }},
        {{
            "type": "content",
            "title": "页面标题",
            "content": "详细内容",
            "points": ["要点1", "要点2", "要点3"]
        }},
        {{
            "type": "end",
            "title": "结束页标题",
            "content": "结束语"
        }}
    ]
}}

## 要求
1. 生成 {page_count} 页 PPT（包含封面、目录和结束页）
2. 页面结构：封面 → 目录 → 内容页（{page_count - 3} 页）→ 结束页
3. 不允许出现 type="section" 的页面，全部用 content 类型
4. 目录页列出各内容页的标题作为目录项
5. 内容要结合知识库材料，体现团日活动特色
6. 每页要点 3-5 个
7. 语言积极向上，符合高校团员青年特点
8. 仅返回 JSON，不要包含其他文字"""


def create_ppt_markdown_prompt(theme: str, knowledge_context: str, requirements: str = "", page_count: int = 8) -> str:
    """创建 Markdown 格式的 PPT 生成 Prompt（用于文本 PPT）"""
    content_count = page_count - 3
    return f"""你是一名高校团支部的宣传委员，请基于以下知识库材料和活动主题，生成一份主题团日活动 PPT 的 Markdown 内容。

## 知识库材料
{knowledge_context}

## 活动主题
{theme}

## 额外要求
{requirements if requirements else "无"}

## Markdown 格式规则
- # 开头 = 封面标题（仅第一行用 #）
- ## 开头 = 每张幻灯片的标题
- ### 开头 = 小标题
- - 开头 = 要点
- 普通文字 = 段落
- --- 单独一行 = 结束页

## 页面结构（共 {page_count} 页）
# 封面标题

## 目录
- 内容一
- 内容二
- 内容三

## 内容页 1
...
## 内容页 2
...

---

谢谢

## 要求
1. 共 {page_count} 页：封面 → 目录 → {content_count} 页内容 → 结束页
2. 内容要结合知识库材料，体现团日活动特色
3. 每页 3-5 个要点
4. 语言积极向上
5. 仅返回 Markdown 文本，不要包含其他文字"""


def create_daily_learning_prompt(category: str = "") -> str:
    category_hint = f"，主题方向：{category}" if category else ""
    return f"""你是一名高校团支部的学习委员，请生成一份"团员每日一学"学习材料{category_hint}。

## 输出格式要求（严格按以下 JSON 格式输出）
{{
    "title": "学习标题",
    "category": "分类（如：政治理论/团务知识/时事政策/榜样故事）",
    "summary": "学习摘要（100字以内）",
    "content": "学习正文（300-500字，适合阅读3-5分钟）",
    "questions": ["思考题1", "思考题2"],
    "reference": "参考来源"
}}

## 要求
1. 内容积极向上，符合主流价值观
2. 语言简洁易懂，适合大学生阅读
3. 结合新时代青年特点
4. 仅返回 JSON，不要包含其他文字"""


def create_ppt_svg_prompt(
    theme: str,
    knowledge_context: str,
    requirements: str = "",
    outline_text: str = "",
    page_count: int = 8,
    template_design_spec: str = "",
    template_viewbox: str = "",
) -> str:
    """创建带设计令牌的 SVG PPT 生成 Prompt（用于 generate-ppt Dify 调用）"""
    from app.services.ppt_design.svg_templates import build_svg_generation_prompt

    return build_svg_generation_prompt(
        theme=theme,
        knowledge_context=knowledge_context,
        requirements=requirements,
        outline_text=outline_text,
        page_count=page_count,
        template_design_spec=template_design_spec,
        template_viewbox=template_viewbox,
    )
