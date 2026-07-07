import sys; sys.path.insert(0,"/app/api")
from app import create_app; app = create_app()[1]
from sqlalchemy import select
from extensions.ext_database import db

with app.app_context():
    from models.account import Tenant
    from models.provider import Provider, ProviderModel, TenantDefaultModel

    tenant = db.session.execute(select(Tenant).limit(1)).scalar()
    print(f"Tenant: {tenant.id} {tenant.name}")

    tdms = db.session.execute(select(TenantDefaultModel).where(TenantDefaultModel.tenant_id == tenant.id)).scalars().all()
    print(f"DefaultModels: {len(tdms)}")
    for t in tdms:
        print(f"  {t.provider_name} model={t.model_name} type={t.model_type}")

    providers = db.session.execute(select(Provider).where(Provider.tenant_id == tenant.id)).scalars().all()
    print(f"Providers: {len(providers)}")
    for p in providers:
        print(f"  {p.provider_name} type={p.provider_type}")
