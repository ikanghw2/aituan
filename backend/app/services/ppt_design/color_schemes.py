"""PPT 设计配色方案 - 基于团建主题自动匹配"""

# 团建主题分类
THEME_KEYWORDS = {
    "era": ["二十大", "二十da", "新时代", "新征程", "强国"],
    "may-fourth": ["五四", "青年节", "爱国", "进步"],
    "volunteer": ["雷锋", "志愿", "服务", "公益", "奉献"],
    "youth": ["青春", "团日", "团务", "团员", "支部"],
    "education": ["教育", "学习", "培训", "理论"],
}

# 完整配色方案
SCHEMES = {
    "era": {
        "name": "奋进红金",
        "primary": "#CC0000",
        "primary_dark": "#8B0000",
        "secondary": "#D4AF37",
        "accent": "#FF6B6B",
        "background": "#FFF8F0",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#666666",
        "text_light": "#FFFFFF",
        "gradient_start": "#CC0000",
        "gradient_end": "#8B0000",
        "deco_color": "#D4AF37",
    },
    "may-fourth": {
        "name": "爱国红蓝",
        "primary": "#C41E3A",
        "primary_dark": "#8B1325",
        "secondary": "#1E3A5F",
        "accent": "#FFD700",
        "background": "#F5F8FC",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#555555",
        "text_light": "#FFFFFF",
        "gradient_start": "#C41E3A",
        "gradient_end": "#1E3A5F",
        "deco_color": "#FFD700",
    },
    "volunteer": {
        "name": "活力青绿",
        "primary": "#00ACC1",
        "primary_dark": "#00838F",
        "secondary": "#43A047",
        "accent": "#FF7043",
        "background": "#F5F9FC",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#666666",
        "text_light": "#FFFFFF",
        "gradient_start": "#00ACC1",
        "gradient_end": "#00838F",
        "deco_color": "#43A047",
    },
    "youth": {
        "name": "青春紫橙",
        "primary": "#7B1FA2",
        "primary_dark": "#4A148C",
        "secondary": "#FF6F00",
        "accent": "#00C853",
        "background": "#FAF5FF",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#666666",
        "text_light": "#FFFFFF",
        "gradient_start": "#7B1FA2",
        "gradient_end": "#4A148C",
        "deco_color": "#FF6F00",
    },
    "education": {
        "name": "沉稳蓝金",
        "primary": "#1565C0",
        "primary_dark": "#0D47A1",
        "secondary": "#FF8F00",
        "accent": "#42A5F5",
        "background": "#F5F8FF",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#555555",
        "text_light": "#FFFFFF",
        "gradient_start": "#1565C0",
        "gradient_end": "#0D47A1",
        "deco_color": "#FF8F00",
    },
    "general": {
        "name": "通用团建",
        "primary": "#1565C0",
        "primary_dark": "#0D47A1",
        "secondary": "#C41E3A",
        "accent": "#FFD54F",
        "background": "#F8F9FA",
        "bg_card": "#FFFFFF",
        "text_dark": "#1A1A1A",
        "text_muted": "#666666",
        "text_light": "#FFFFFF",
        "gradient_start": "#1565C0",
        "gradient_end": "#0D47A1",
        "deco_color": "#C41E3A",
    },
}


def classify_theme(theme: str) -> str:
    """根据主题字符串自动匹配配色方案"""
    theme_lower = theme.lower()
    for category, keywords in THEME_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in theme_lower:
                return category
    return "general"


def get_color_scheme(theme: str) -> dict:
    """获取主题对应的完整配色方案"""
    category = classify_theme(theme)
    return SCHEMES.get(category, SCHEMES["general"]).copy()