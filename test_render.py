import json
from app.services.ppt_service import create_ppt_from_json

data = {
    "title": "Test",
    "theme_color": "#0072C6",
    "pages": [
        {"type": "cover", "title": "Test", "subtitle": "Sub"},
        {"type": "catalog", "title": "目录", "points": ["A", "B"]},
        {"type": "section", "title": "Section"},
        {"type": "content", "layout": "bullets", "title": "Bullets", "content": "Core", "points": ["1", "2"]},
        {"type": "content", "layout": "cards", "title": "Cards", "items": [
            {"icon": "★", "title": "Card1", "desc": "Desc1"},
            {"icon": "★", "title": "Card2", "desc": "Desc2"}
        ]},
        {"type": "content", "layout": "process", "title": "Process", "steps": ["Step1", "Step2", "Step3"]},
        {"type": "content", "layout": "two_column", "title": "Compare", "left": "Left", "right": "Right"},
        {"type": "content", "layout": "timeline", "title": "Timeline", "points": ["2024 Event", "2025 Event"]},
        {"type": "content", "layout": "quote", "title": "Quote", "content": "Quote text", "subtitle": "Source"},
        {"type": "summary", "title": "Summary", "content": "Done"}
    ]
}

import os
path = "/tmp/test_out.pptx"
try:
    create_ppt_from_json(data, path)
    print("OK:", path, os.path.getsize(path))
except Exception as e:
    import traceback
    traceback.print_exc()
