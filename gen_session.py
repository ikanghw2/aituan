import sys; sys.path.insert(0,"/app/api")
from app import create_app
from flask import session as flask_session
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import generate_password_hash

flask_app = create_app()[1]

with flask_app.app_context():
    from extensions.ext_database import db
    from sqlalchemy import select
    from sqlalchemy import update
    from models.account import Account, DifySetup
    from datetime import datetime, timezone
    from configs import dify_config

    # 1. Fix password
    account = db.session.execute(select(Account).where(Account.email == "admin@tuanwei.com")).scalar()
    account.password = generate_password_hash("admin123")
    db.session.commit()
    print("1. Password fixed")

    # 2. Ensure setup record
    setup = db.session.execute(select(DifySetup).limit(1)).scalar()
    if not setup:
        setup = DifySetup(version="1.14.2", setup_at=datetime.now(timezone.utc))
        db.session.add(setup)
        db.session.commit()
    print("2. Setup verified")

    # 3. Generate signed session cookie
    s = URLSafeTimedSerializer(
        dify_config.SECRET_KEY,
        salt='cookie-session',
        signer_kwargs={'key_derivation': 'hmac'}
    )
    session_data = {"user_id": str(account.id), "_fresh": True, "_id": str(account.id)}
    cookie = s.dumps(session_data)
    print(f"\n3. Copy this cookie value:\n\n{cookie}\n")

    # 4. Also print Flask session format
    print(f"\n4. Set in browser as:\nsession={cookie}")
