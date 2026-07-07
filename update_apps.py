"""Update all apps to use built-in OpenAI provider"""
import sys, json
sys.path.insert(0,"/app/api")
from app import create_app; app = create_app()[1]
from sqlalchemy import select
from extensions.ext_database import db

with app.app_context():
    from models.account import Tenant
    from models.app import App, AppModelConfig

    tenant = db.session.execute(select(Tenant).limit(1)).scalar()
    tenant_id = tenant.id

    apps = db.session.execute(select(App).where(App.tenant_id == tenant_id)).scalars().all()
    for app_obj in apps:
        print(f"App: {app_obj.id} {app_obj.name} mode={app_obj.mode}")

        # Get the model config
        config = db.session.execute(
            select(AppModelConfig).where(AppModelConfig.id == app_obj.app_model_config_id)
        ).scalar()
        if config and config.model_dict:
            model = config.model_dict
            old_provider = model.get("provider", "")
            print(f"  Current provider: {old_provider}, model: {model.get('name', '')}")
            if old_provider == "langgenius/openai/openai":
                model["provider"] = "openai"
                config.model_dict = model
                db.session.flush()
                print(f"  Updated to: openai")
            elif old_provider == "openai":
                print(f"  Already using openai")

    db.session.commit()
    print("\nAll apps updated!")
