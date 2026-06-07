from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "车辆轻量化材料管理系统"
    DATABASE_URL: str = "sqlite:///./lightweight_materials.db"
    SECRET_KEY: str = "lightweight-materials-secret-key-2024"

    class Config:
        case_sensitive = True


settings = Settings()
