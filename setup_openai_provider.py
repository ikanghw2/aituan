"""Configure built-in OpenAI provider with DeepSeek credentials"""
import sys, json
sys.path.insert(0,"/app/api")
from app import create_app; app = create_app()[1]
from sqlalchemy import select
from extensions.ext_database import db

with app.app_context():
    from models.account import Tenant
    from models.provider import Provider, ProviderModel, ProviderCredential, ProviderType, TenantDefaultModel

    tenant = db.session.execute(select(Tenant).limit(1)).scalar()
    tenant_id = tenant.id

    # 1. Add the built-in OpenAI provider (type=system)
    provider = db.session.execute(
        select(Provider).where(
            Provider.tenant_id == tenant_id,
            Provider.provider_name == "openai",
        )
    ).scalar()
    if not provider:
        provider = Provider(
            tenant_id=tenant_id,
            provider_name="openai",
            provider_type=ProviderType.SYSTEM,
            is_valid=True,
        )
        db.session.add(provider)
        db.session.flush()
        print(f"Created provider: openai (SYSTEM)")

    # 2. Set credentials
    cred = db.session.execute(
        select(ProviderCredential).where(
            ProviderCredential.tenant_id == tenant_id,
            ProviderCredential.provider_name == "openai",
        )
    ).scalar()
    if not cred:
        cred = ProviderCredential(
            tenant_id=tenant_id,
            provider_name="openai",
            credential_name="default",
            encrypted_config=json.dumps({
                "openai_api_key": "sk-REDACTED",
                "openai_api_base": "https://api.deepseek.com/v1",
            }),
        )
        db.session.add(cred)
        db.session.flush()
        print("Created ProviderCredential for openai")

    # 3. Add provider model
    pm = db.session.execute(
        select(ProviderModel).where(
            ProviderModel.tenant_id == tenant_id,
            ProviderModel.provider_name == "openai",
            ProviderModel.model_name == "deepseek-chat",
        )
    ).scalar()
    if not pm:
        pm = ProviderModel(
            tenant_id=tenant_id,
            provider_name="openai",
            model_name="deepseek-chat",
            model_type="llm",
        )
        db.session.add(pm)
        db.session.flush()
        print("Created ProviderModel for openai/deepseek-chat")

    # 4. Update TenantDefaultModel
    tdm = db.session.execute(
        select(TenantDefaultModel).where(
            TenantDefaultModel.tenant_id == tenant_id,
            TenantDefaultModel.model_name == "deepseek-chat",
        )
    ).scalar()
    if tdm:
        tdm.provider_name = "openai"
        print("Updated TenantDefaultModel")

    db.session.commit()
    print("All configured!")
