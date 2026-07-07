import sys; sys.path.insert(0,"/app/api")
from app import create_app
from sqlalchemy import select
flask_app = create_app()[1]

with flask_app.app_context():
    from extensions.ext_database import db
    from models.account import Account, DifySetup
    from werkzeug.security import generate_password_hash
    from datetime import datetime, timezone

    # Fix password
    account = db.session.execute(select(Account).where(Account.email == "admin@tuanwei.com")).scalar()
    account.password = generate_password_hash("admin123")
    db.session.commit()
    print(f"Password updated: {account.password[:60]}...")

    # Check/fix setup record
    setup = db.session.execute(select(DifySetup).limit(1)).scalar()
    if not setup:
        setup = DifySetup(version="1.14.2", setup_at=datetime.now(timezone.utc))
        db.session.add(setup)
        db.session.commit()
        print("Created setup record")
    else:
        print(f"Setup exists: {setup.version}")

    print("Done")
