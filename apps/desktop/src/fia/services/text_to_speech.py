"""Đọc văn bản bằng Edge TTS.

Hai luồng: một luồng tạo file âm thanh, một luồng phát. Câu sau được tạo
trong lúc câu trước đang phát nên giữa các câu không bị ngắt quãng dài.
"""
import asyncio
import itertools
import queue
import threading
from pathlib import Path

import edge_tts
import pygame

from fia.log import log

VOICE = "vi-VN-HoaiMyNeural"
RATE = "+25%"
PITCH = "+50Hz"
PREFETCH = 3


class TextToSpeech:
    def __init__(self, temp_dir):
        self._temp_dir = Path(temp_dir)
        self._texts = queue.Queue()
        self._clips = queue.Queue(maxsize=PREFETCH)
        self._ids = itertools.count()
        self._lock = threading.Lock()
        self._generation = 0  # Tăng lên khi ngắt lời; mục cũ bị bỏ
        self._pending = 0
        self._playing = False
        threading.Thread(target=self._synthesize_loop, daemon=True).start()
        threading.Thread(target=self._play_loop, daemon=True).start()

    def speak(self, text):
        if not text:
            return
        with self._lock:
            self._pending += 1
            self._texts.put((self._generation, text))

    def interrupt(self):
        with self._lock:
            self._generation += 1

    def is_speaking(self):
        """Còn câu đang phát hoặc đang chờ."""
        with self._lock:
            return self._pending > 0

    def is_playing(self):
        """Đang có tiếng phát ra."""
        return self._playing

    def _is_current(self, generation):
        with self._lock:
            return generation == self._generation

    def _done(self):
        with self._lock:
            self._pending -= 1

    def _synthesize_loop(self):
        while True:
            generation, text = self._texts.get()
            path = self._temp_dir / f"tts_{next(self._ids)}.mp3"
            try:
                if not self._is_current(generation):
                    self._done()
                    continue
                self._synthesize(text, path)
            except Exception as e:
                log("TTS_ERROR", f"Lỗi tạo giọng: {e}")
                self._done()
                continue
            self._clips.put((generation, path))

    def _play_loop(self):
        while True:
            generation, path = self._clips.get()
            try:
                if self._is_current(generation):
                    self._play(generation, path)
            except Exception as e:
                log("TTS_ERROR", f"Lỗi phát giọng: {e}")
            finally:
                self._playing = False
                path.unlink(missing_ok=True)
                self._done()

    def _synthesize(self, text, path):
        asyncio.run(edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(str(path)))

    def _play(self, generation, path):
        channel = pygame.mixer.Sound(str(path)).play()
        self._playing = channel is not None
        while channel and channel.get_busy():
            if not self._is_current(generation):
                channel.stop()
                break
            pygame.time.wait(20)
