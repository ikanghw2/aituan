from openai import OpenAI
from typing import Optional, List
from app.core.config import settings

# Initialize DeepSeek client (OpenAI-compatible)
client = OpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url=settings.DEEPSEEK_API_URL,
)

# Prompt templates for different document types
PROMPT_TEMPLATES = {
    "news": """你是一名高校团支书的宣传委员，请根据以下活动信息撰写一篇新闻稿。
要求：
1. 标题简洁有力
2. 正文包含：活动背景、活动过程、活动成效、未来展望
3. 语气积极向上，体现团员青年的精神风貌
4. 字数 300-500 字

活动信息：
{context}

请生成新闻稿：""",

    "minutes": """你是一名高校团支部的会议记录员，请根据以下会议内容生成会议纪要。
要求：
1. 包含：会议基本信息、参会情况、会议议程、讨论内容、决议事项
2. 条理清晰，重点突出
3. 语言正式规范

会议信息：
{context}

请生成会议纪要：""",

    "plan": """你是一名高校团支书，请根据以下信息策划一份主题团日活动方案。
要求：
1. 包含：活动主题、活动目的、活动时间地点、参与对象、活动流程、预期效果
2. 创新性强，结合实际
3. 格式规范，可执行性强

活动信息：
{context}

请生成活动策划方案：""",

    "summary": """你是一名高校团支书，请根据以下信息撰写一份工作总结。
要求：
1. 包含：工作回顾、主要成效、存在问题、改进计划
2. 数据详实，实事求是
3. 语言简练，重点突出

工作信息：
{context}

请生成工作总结：""",

    "recommend": """你是一名高校团支部委员会成员，请根据以下信息撰写一份推优入党推荐意见。
要求：
1. 包含：思想政治、学习工作、生活作风、群众基础等方面评价
2. 实事求是，语言规范
3. 字数 200-300 字

团员信息：
{context}

请生成推荐意见：""",

    "abstract": """请根据以下内容生成一段简洁的摘要（不超过100字）。
要求：概括核心内容，语言通顺，保留关键信息。

内容：
{context}

请生成摘要：""",
}


def generate_document(doc_type: str, context: str) -> Optional[str]:
    """调用 DeepSeek API 生成文档"""
    if doc_type not in PROMPT_TEMPLATES:
        raise ValueError(f"不支持的文档类型: {doc_type}")

    prompt = PROMPT_TEMPLATES[doc_type].format(context=context)

    try:
        response = client.chat.completions.create(
            model=settings.DEEPSEEK_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"AI 生成失败: {str(e)}")


def chat_with_ai(question: str, history: list = None) -> str:
    """AI 智能问答（团务知识库）"""
    system_prompt = """你是 AI 团务助手，专门回答高校共青团工作相关的问题。
你可以回答以下方面的问题：
1. 团务知识（三会两制一课、团员发展、团费标准等）
2. 团日活动策划建议
3. 推优入党流程
4. 评优评先标准
5. 智慧团建操作指南
6. 其他共青团相关工作

请用简洁、专业的中文回答。"""

    messages = [{"role": "system", "content": system_prompt}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=settings.DEEPSEEK_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"AI 问答失败: {str(e)}")


SURVEY_ANALYSIS_PROMPT = """你是一名高校团务工作研究专家，请根据以下团支书调研统计数据生成分析报告。

调研统计数据（JSON格式）：
{stats_json}

请按以下结构生成分析报告（用中文，简洁专业）：

## 一、调研概述
总结样本量、样本特征（年级分布、专业分布等），2-3句。

## 二、时间投入分析
分析团支书各项工作的耗时分布，指出最耗时的环节和整体工作负担情况。

## 三、数字化支撑现状
分析当前各学校团务平台的建设情况、13个流程步骤中哪些已有系统支撑、哪些仍靠手工。

## 四、核心痛点分析
根据痛点的选择频率，分析团支书面临的最大挑战是什么。

## 五、功能需求优先级建议
基于时间投入、支撑缺口和痛点数据，给出功能开发的优先级排序和具体建议。

请用数据说话，每个结论都要引用统计数据的支撑。"""


def generate_survey_analysis(stats_json: str) -> Optional[str]:
    """调用 DeepSeek 分析问卷数据"""
    prompt = SURVEY_ANALYSIS_PROMPT.format(stats_json=stats_json)
    try:
        response = client.chat.completions.create(
            model=settings.DEEPSEEK_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=3000,
        )
        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"问卷分析生成失败: {str(e)}")
