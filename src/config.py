import os
from pydantic_settings import BaseSettings

# Calculate the precise absolute path of the root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Settings(BaseSettings):
    SECRET_KEY: str = "SUPER_SECRET_DEVELOPMENT_KEY_CHANGE_THIS_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Force database file to exist strictly in the root directory root frame
    DATABASE_URL: str = f"sqlite:///{os.path.join(BASE_DIR, 'cybersakhi.db')}"

    class Config:
        env_file = ".env"

settings = Settings()