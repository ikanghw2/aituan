from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import auth, members, meetings, activities, notifications, ai, dashboard, knowledge, agent, learning, templates, wework_callback, logo as logo_router, layout_templates, survey as survey_router
import os

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="高校团支书 AI 全流程管理平台后端 API",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for uploads (PPT, knowledge docs, etc.)
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Register routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(members.router, prefix="/api/v1")
app.include_router(meetings.router, prefix="/api/v1")
app.include_router(activities.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(knowledge.router, prefix="/api/v1")
app.include_router(agent.router, prefix="/api/v1")
app.include_router(learning.router, prefix="/api/v1")
app.include_router(templates.router, prefix="/api/v1")
app.include_router(wework_callback.router, prefix="/api/v1/wework")
app.include_router(logo_router.router, prefix="/api/v1")
app.include_router(layout_templates.router, prefix="/api/v1")
app.include_router(survey_router.router, prefix="/api/v1")


@app.on_event("startup")
def on_startup():
    """Initialize database tables and sync templates on startup."""
    try:
        Base.metadata.create_all(bind=engine)
        print(">>> Database tables created successfully")
    except Exception as e:
        print(f"!!! Database connection failed: {e}")
        print("   The API will still start, but database features won't work.")

    # Sync layout templates from ppt-master
    try:
        from app.core.database import SessionLocal
        from app.services.layout_template_service import sync_layout_templates
        db = SessionLocal()
        try:
            count = sync_layout_templates(db)
            print(f">>> Synced {count} layout templates")
        finally:
            db.close()
    except Exception as e:
        print(f"!!! Template sync failed (non-fatal): {e}")


@app.get("/")
def root():
    return {"message": f"{settings.APP_NAME} API is running", "version": settings.APP_VERSION}


@app.get("/health")
def health():
    return {"status": "ok"}
