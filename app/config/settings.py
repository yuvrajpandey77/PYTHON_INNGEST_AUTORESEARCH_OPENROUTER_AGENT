from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)

class Settings:
    openrouter_api_key: str
    openrouter_model: str
    http_referer: str
    app_title: str
    reports_dir: Path
    memory_file: Path
    max_rounds: int = 3

def get_settings() -> Settings:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is missing")

    return Settings(
        openrouter_api_key=api_key,
        openrouter_model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o").strip(),
        http_referer=os.getenv("OPENROUTER_HTTP_REFERER", "http://localhost:8000").strip(),
        app_title=os.getenv("OPENROUTER_APP_TITLE", "python-autoresearch").strip(),
        reports_dir=Path("reports"),
        memory_file=Path("memory/experiments.json"),
        max_rounds=int(os.getenv("MAX_ROUNDS", "3"))
    )


settings = get_settings()