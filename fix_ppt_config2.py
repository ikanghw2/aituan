"""Simplify Dify prompt for faster SVG generation"""
import sys; sys.path.insert(0, "/app/api")
from app import create_app
from sqlalchemy import text
from datetime import datetime, timezone

PROMPT = (
    '你是一位PPT设计师。生成简洁的SVG幻灯片。\n\n'
    '规则：\n'
    '1. 每页用 <hr class="slide"> 分隔\n'
    '2. 每页尺寸：viewBox="0 0 1920 1080" 16:9\n'
    '3. 使用简单形状（rect, circle, text, line）\n'
    '4. 使用内联样式 fill/stroke/font-size\n'
    '5. 不用mask/style/foreignObject/animate\n\n'
    '第一页-封面示例：\n'
    '<svg viewBox="0 0 1920 1080">\n'
    '<rect width="1920" height="1080" fill="#CC0000"/>\n'
    '<text x="960" y="480" font-size="72" font-weight="bold" fill="#FFD700" text-anchor="middle">标题</text>\n'
    '<text x="960" y="560" font-size="36" fill="white" text-anchor="middle">副标题</text>\n'
    '</svg>\n\n'
    '要求：\n'
    '1. 共6页左右\n'
    '2. 第一页封面，最后一页总结\n'
    '3. 每页2-4个要点\n'
    '4. 保持SVG简洁，不要过度设计\n'
    '5. 只输出SVG代码'
)

app = create_app()[1]
with app.app_context():
    from extensions.ext_database import db
    db.session.execute(text("DELETE FROM app_model_configs WHERE app_id = 'b9175d59-bdd9-4774-bdad-409c489923e3'"))
    db.session.flush()
    row = db.session.execute(text("SELECT * FROM app_model_configs WHERE app_id='09b66d58-2324-4734-8937-54341a08ac01' LIMIT 1")).fetchone()
    cols = [desc[0] for desc in db.session.execute(text("SELECT * FROM app_model_configs WHERE app_id='09b66d58-2324-4734-8937-54341a08ac01' LIMIT 0")).cursor.description]
    now = datetime.now(timezone.utc)
    insert_cols, insert_vals = [], []
    for i, col in enumerate(cols):
        if col in ('id',): continue
        insert_cols.append(col)
        val = row[i]
        if col == 'app_id': val = 'b9175d59-bdd9-4774-bdad-409c489923e3'
        elif col == 'pre_prompt': val = PROMPT
        elif col in ('created_at', 'updated_at'): val = now
        insert_vals.append(val)
    col_names = ','.join(insert_cols)
    placeholders = ','.join([':' + c for c in insert_cols])
    db.session.execute(text(f"INSERT INTO app_model_configs ({col_names}) VALUES ({placeholders})"), dict(zip(insert_cols, insert_vals)))
    db.session.commit()
    print("Simplified SVG prompt OK")
