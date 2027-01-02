import os
from pathlib import Path

from dotenv import load_dotenv

# apps/desktop/src/fia/config.py -> thư mục gốc của repo
REPO_ROOT = Path(__file__).resolve().parents[4]
load_dotenv(REPO_ROOT / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# "google" hoặc "gemini"
STT_ENGINE = os.getenv("FIA_STT", "google").strip().lower()

WINDOW_SIZE = int(os.getenv("FIA_WINDOW_SIZE", "240"))
SOUND_VOLUME = int(os.getenv("FIA_SOUND_VOLUME", "60"))  # Tiếng kêu, 0-100; 0 là tắt
FPS = 60
WINDOW_TITLE = "Fia"
