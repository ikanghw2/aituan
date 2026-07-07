from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
from app.core.config import settings

# SQLite needs check_same_thread=False for FastAPI
connect_args = {}
if settings.DB_TYPE == "sqlite":
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.db_url,
    connect_args=connect_args,
    echo=settings.DEBUG,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
