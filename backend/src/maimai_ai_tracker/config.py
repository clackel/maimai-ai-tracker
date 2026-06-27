from functools import lru_cache
from pathlib import Path
import os

from dotenv import load_dotenv
from pydantic import BaseModel


ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")


class Settings(BaseModel):
    lxns_api_base: str = os.getenv("LXNS_API_BASE", "https://maimai.lxns.net/api/v0")
    lxns_asset_base: str = os.getenv("LXNS_ASSET_BASE", "https://assets2.lxns.net/maimai")
    lxns_developer_token: str = os.getenv("LXNS_DEVELOPER_TOKEN", "")
    ai_api_key: str = os.getenv("AI_API_KEY", "")
    ai_base_url: str = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
    ai_model: str = os.getenv("AI_MODEL", "deepseek-chat")
    ai_max_tokens: int = int(os.getenv("AI_MAX_TOKENS", "900"))
    ai_budget_tokens: int = int(os.getenv("AI_BUDGET_TOKENS", "6000"))
    log_dir: Path = ROOT_DIR / os.getenv("LOG_DIR", "logs")


@lru_cache
def get_settings() -> Settings:
    return Settings()
