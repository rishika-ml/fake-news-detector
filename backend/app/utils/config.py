from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    groq_api_key: Optional[str] = None
    model_path: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models/best_text_model.pth"))
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

config = Settings()

# Ensure model directory exists
os.makedirs(os.path.dirname(config.model_path) if os.path.dirname(config.model_path) else "models", exist_ok=True)