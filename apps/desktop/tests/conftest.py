import os
import sys

# Windows và macOS chạy với driver màn hình thật; Linux trên CI thì không có màn hình
if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
