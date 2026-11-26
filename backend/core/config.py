import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "backend" / "data"
DB_PATH = BASE_DIR / "backend" / "affinix.db"

class Settings(BaseModel):
    app_name: str = "Affinix"
    app_version: str = "1.0.0"
    db_path: str = str(DB_PATH)
    embedding_dim: int = 64
    rrf_k: int = 60
    default_top_k: int = 10
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

settings = Settings()
