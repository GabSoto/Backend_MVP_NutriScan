import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "NutriSnap API"
    PROJECT_VERSION: str = "0.1.0"
    
    # API Keys & Credentials
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    FATSECRET_CLIENT_ID: str = os.getenv("FATSECRET_CLIENT_ID", "")
    FATSECRET_CLIENT_SECRET: str = os.getenv("FATSECRET_CLIENT_SECRET", "")
    
    # JWT Security
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "super-secret-key-change-it-in-production")
    JWT_EXPIRE_HOURS: int = int(os.getenv("JWT_EXPIRE_HOURS", "24"))
    
    # App Settings
    MAX_IMAGE_SIZE_MB: int = int(os.getenv("MAX_IMAGE_SIZE_MB", "5"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./nutrisnap.db")

settings = Settings()
