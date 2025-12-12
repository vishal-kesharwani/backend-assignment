from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    MASTER_DB_NAME: str = "master_db"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecret-change-in-production")
    ALGORITHM: str = "HS256"

    class Config:
        env_file = ".env"

settings = Settings()
