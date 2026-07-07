import sys
sys.path.insert(0, "/app/api")
from app import create_app
app = create_app()[1]
from sqlalchemy import select
from extensions.ext_database import db

with app.app_context():
    from models.provider import Provider, ProviderModel, ProviderCredential

    providers = db.session.execute(select(Provider)).scalars().all()
    print(f"Providers: {len(providers)}")
    for p in providers:
        print(f"  {p.provider_name} tenant={p.tenant_id}")

    creds = db.session.execute(select(ProviderCredential)).scalars().all()
    print(f"Credentials: {len(creds)}")
    for c in creds:
        print(f"  {c.id} provider={c.provider_name} tenant={c.tenant_id} is_valid={c.is_valid}")
        if c.credentials:
            print(f"    credentials={c.credentials[:100]}")
