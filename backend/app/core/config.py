from pydantic import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "AI团务管理平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database - default to SQLite for easy local dev
    DB_TYPE: str = "sqlite"
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "ai_tuanwei"
    DATABASE_URL: Optional[str] = None

    @property
    def db_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        if self.DB_TYPE == "sqlite":
            return "sqlite:///./ai_tuanwei.db"
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # JWT
    JWT_SECRET_KEY: str = "change-this-to-a-secure-random-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # Enterprise WeChat
    WEWORK_CORP_ID: str = ""
    WEWORK_AGENT_ID: str = ""
    WEWORK_SECRET: str = ""
    WEWORK_TOKEN: str = ""
    WEWORK_ENCODING_AES_KEY: str = ""

    # AI (DeepSeek)
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"

    # AI Image Generation (gpt-image-2)
    IMAGE_GEN_API_KEY: str = "sk-REDACTED"
    IMAGE_GEN_API_URL: str = "https://grsai.dakka.com.cn/v1/chat/completions"
    IMAGE_GEN_MODEL: str = "gpt-image-2"
    STYLE_EXTRACT_API_URL: str = "https://qmy27nhsd9.apifox.cn/452409160e0/v1/responses"
    STYLE_EXTRACT_MODEL: str = "gpt-5.5"

    # Dify (AI Knowledge Base Platform)
    DIFY_BASE_URL: str = ""
    DIFY_API_KEY: str = ""
    DIFY_ADMIN_EMAIL: str = "admin@tuanwei.com"
    DIFY_ADMIN_PASSWORD: str = "admin123"
    DIFY_PPT_APP_KEY: str = ""
    DIFY_LEARNING_APP_KEY: str = ""

    # Upload
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
