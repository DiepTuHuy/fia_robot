"""Tìm và phát nhạc từ YouTube."""
import shutil
from pathlib import Path

import pygame
from yt_dlp import YoutubeDL

from fia import config
from fia.log import log


def find_ffmpeg():
    local = config.REPO_ROOT / "ffmpeg.exe"
    return str(local) if local.exists() else shutil.which("ffmpeg")


class MusicPlayer:
    def __init__(self, temp_dir):
        self._file = Path(temp_dir) / "music.mp3"
        self.volume = 50  # 0-100
        self._apply_volume()

    def _apply_volume(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.volume / 100)

    def change_volume(self, amount):
        self.volume = max(0, min(100, self.volume + amount))
        self._apply_volume()
        log("MUSIC", f"Âm lượng: {self.volume}%")

    def play_from_youtube(self, title):
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            log("MUSIC_ERROR", "Không tìm thấy ffmpeg. Xem phần Cài đặt trong README.")
            return False
        log("MUSIC", f"Đang tìm: {title}")
        self.stop()
        self._file.unlink(missing_ok=True)
        options = {
            "format": "bestaudio/best",
            "ffmpeg_location": ffmpeg,
            "outtmpl": str(self._file.with_suffix("")),
            "noplaylist": True,
            "default_search": "ytsearch1",
            "quiet": True,
            "no_warnings": True,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
        try:
            with YoutubeDL(options) as ydl:
                ydl.extract_info(title, download=True)
            pygame.mixer.music.load(str(self._file))
            self._apply_volume()
            pygame.mixer.music.play()
            return True
        except Exception as e:
            log("MUSIC_ERROR", f"Không phát được: {e}")
            return False

    def stop(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()

    def pause(self):
        pygame.mixer.music.pause()

    def resume(self):
        pygame.mixer.music.unpause()

    def is_playing(self):
        return bool(pygame.mixer.get_init()) and pygame.mixer.music.get_busy()
