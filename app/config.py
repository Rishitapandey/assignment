from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "exam_platform"
    redis_url: Optional[str] = "redis://localhost:6379/0"
    celery_broker_url: Optional[str] = "redis://localhost:6379/1"
    celery_result_backend: Optional[str] = "redis://localhost:6379/2"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

