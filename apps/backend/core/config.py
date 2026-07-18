from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]
RESOURCE_ROOT = Path(getattr(sys, "_MEIPASS", PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")


def _data_dir() -> Path:
    """Use a writable per-user folder when distributed as a Windows app."""
    if os.name == "nt":
        return Path(os.getenv("LOCALAPPDATA", str(PROJECT_ROOT))) / "JARVIS"
    return PROJECT_ROOT / "data"


@dataclass(frozen=True)
class Settings:
    data_dir: Path = _data_dir()
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY") or None
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    tts_voice: str = os.getenv("TTS_VOICE", "th-TH-NiwatNeural")
    confirmation_ttl_seconds: int = 30
    allowed_apps: tuple[str, ...] = tuple(
        item.strip().lower()
        for item in os.getenv(
            "JARVIS_ALLOWED_APPS", "notepad,calculator,visual_studio_code,photos"
        ).split(",")
        if item.strip()
    )


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
