import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./voting.db"

    secret_key: str = "insecure-dev-key-change-me"
    access_token_expire_minutes: int = 120
    admin_username: str = "admin"
    admin_password: str = "admin123"

    fingerprint_match_threshold: float = 0.12

    upload_dir: str = "uploads"

    class Config:
        env_file = ".env"


settings = Settings()

os.makedirs(os.path.join(settings.upload_dir, "fingerprints"), exist_ok=True)
os.makedirs(os.path.join(settings.upload_dir, "candidates"), exist_ok=True)
