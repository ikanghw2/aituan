"""Configure OpenAI provider with DeepSeek credentials directly in DB"""
import sys, json
sys.path.insert(0, "/app/api")
from app import create_app
app = create_app()[1]
from sqlalchemy import select
from extensions.ext_database import db

with app.app_context():
    from models.provider import Provider, ProviderCredential, ProviderType
    from models.tenant import Tenant

    # Get the first tenant
    tenant = db.session.execute(select(Tenant).limit(1)).scalar()
    tenant_id = tenant.id
    print(f"Tenant: {tenant_id}")

    # For built-in providers, Dify uses a different table. Let me check
    # if there's a tenant_default_models or provider_model table
    from models.provider import TenantDefaultModel
    tdms = db.session.execute(select(TenantDefaultModel)).scalars().all()
    for t in tdms:
        print(f"Default model: provider={t.provider_name} model={t.model_name} type={t.model_type}")

    # Check the existing plugin provider
    providers = db.session.execute(select(Provider).where(Provider.tenant_id == tenant_id)).scalars().all()
    for p in providers:
        print(f"Provider: {p.provider_name} type={p.provider_type}")

    # Check ProviderModel
    from models.provider import ProviderModel
    pms = db.session.execute(select(ProviderModel).where(ProviderModel.tenant_id == tenant_id)).scalars().all()
    for pm in pms:
        print(f"PM: {pm.provider_name} model={pm.model_name} type={pm.model_type}")
