from datetime import datetime, timezone
from pathlib import Path
import json
import re
from typing import Any

from app.config.settings import settings


def ensure_runtime_dirs() -> None:
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.memory_file.parent.mkdir(parents=True, exist_ok=True)
    if not settings.memory_file.exists():
        settings.memory_file.write_text("[]", encoding="utf-8")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug or "report"

def save_report(topic: str, markdown: str) -> str:
    ensure_runtime_dirs()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    filename = f"{stamp}--{slugify(topic)}.md"
    path = settings.reports_dir / filename
    path.write_text(markdown, encoding="utf-8")
    return str(path)

def append_experiment(record: dict[str, Any]) -> str:
    ensure_runtime_dirs()

    try:
        history = json.loads(settings.memory_file.read_text(encoding="utf-8"))
        if not isinstance(history, list):
            history = []
    except Exception:
        history = []

    history.append(record)
    settings.memory_file.write_text(
        json.dumps(history, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return str(settings.memory_file)
