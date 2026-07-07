"""Generate Flask session cookie for Dify admin user"""
import sys; sys.path.insert(0,"/app/api")
from app import create_app
from sqlalchemy import select
from flask import session as flask_session
from itsdangerous import URLSafeTimedSerializer as Serializer
import json

flask_app = create_app()[1]

with flask_app.app_context():
    from extensions.ext_database import db
    from models.account import Account
    from configs import dify_config

    account = db.session.execute(
        select(Account).where(Account.email == "admin@tuanwei.com")
    ).scalar()

    # Create session data directly using Flask's session serializer
    s = Serializer(dify_config.SECRET_KEY, salt='cookie-session', signer_kwargs={'key_derivation': 'hmac'})

    session_data = {"user_id": str(account.id), "_fresh": True, "_id": str(account.id)}

    # Flask uses URLSafeTimedSerializer for sessions
    cookie_value = s.dumps(session_data)

    print(f"Session cookie value:\n{session_data}")

    # Also generate a JWT token for API access
    import jwt, datetime
    payload = {
        "user_id": str(account.id),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=30),
        "iss": "CONSOLE_API",
        "sub": "Console API Passport"
    }
    token = jwt.encode(payload, dify_config.SECRET_KEY, algorithm="HS256")
    print(f"\nAPI Token:\n{token}")
