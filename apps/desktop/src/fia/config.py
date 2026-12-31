import os
from pathlib import Path

from dotenv import load_dotenv

# apps/desktop/src/fia/config.py -> thư mục gốc của repo
REPO_ROOT = Path(__file__).resolve().parents[4]
load_dotenv(REPO_ROOT / ".env")

EYES_DIR = REPO_ROOT / "assets" / "eyes"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# "google" hoặc "gemini"
STT_ENGINE = os.getenv("FIA_STT", "google").strip().lower()

SCREEN_SIZE = (240, 240)
FPS = 60
WINDOW_TITLE = "Fia"
