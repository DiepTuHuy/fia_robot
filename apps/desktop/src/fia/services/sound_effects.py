"""Phát tiếng kêu của Fia qua loa."""
import queue
import threading

import numpy as np
import pygame

from fia.log import log
from fia.services.sound_bank import CUES, TOUCH_SOUNDS, VOICES, render

VOICE_CHANNEL = 0
CUE_CHANNELS = (1, 2, 3)
FADE_MS = 120
LATE = 3    # Hàng chờ dài hơn thì bỏ, tiếng kêu trễ nghe còn lệch hơn


class SoundEffects:
    """Tạo âm thanh ở luồng riêng để hình không bị khựng."""

    def __init__(self, volume, rng=None):
        """volume: 0-100."""
        self._volume = max(0, min(100, volume)) / 100
        self._rng = rng or np.random.default_rng()
        self._last = {}
        self._next_cue = 0
        self._generation = 0
        self._lock = threading.Lock()
        self._jobs = queue.Queue(maxsize=LATE)
        self.muted = False
        self.enabled = bool(pygame.mixer.get_init()) and self._volume > 0
        if self.enabled:
            # Chừa kênh riêng, giọng đọc dùng các kênh còn lại
            pygame.mixer.set_reserved(1 + len(CUE_CHANNELS))
            threading.Thread(target=self._loop, daemon=True).start()

    def voice(self, emotion, level=1.0):
        """Kêu một tiếng theo cảm xúc, khác câu vừa dùng."""
        phrases = VOICES.get(emotion)
        if phrases:
            choices = [i for i in range(len(phrases)) if i != self._last.get(emotion)] or [0]
            pick = self._last[emotion] = int(self._rng.choice(choices))
            self._add(VOICE_CHANNEL, phrases[pick], level)

    def cue(self, emotion, index, level=1.0):
        self._add_cue(CUES[emotion][index].phrase, level)

    def touch(self, kind):
        if kind in TOUCH_SOUNDS:
            self._add_cue(TOUCH_SOUNDS[kind], 1.0)

    def stop(self):
        """Im ngay, bỏ cả tiếng đang chờ."""
        with self._lock:
            self._generation += 1
            if self.enabled and pygame.mixer.get_init():
                for channel in (VOICE_CHANNEL, *CUE_CHANNELS):
                    pygame.mixer.Channel(channel).fadeout(FADE_MS)

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted:
            self.stop()
        return self.muted

    def _add_cue(self, phrase, level):
        self._next_cue = (self._next_cue + 1) % len(CUE_CHANNELS)
        self._add(CUE_CHANNELS[self._next_cue], phrase, level)

    def _add(self, channel, phrase, level):
        if self.enabled and not self.muted:
            try:
                self._jobs.put_nowait((self._generation, channel, phrase, level))
            except queue.Full:
                pass

    def _loop(self):
        while True:
            generation, channel, phrase, level = self._jobs.get()
            try:
                self._play(generation, channel, phrase, level)
            except Exception as e:
                log("SOUND_ERROR", f"Không phát được tiếng: {e}")

    def _play(self, generation, channel, phrase, level):
        mixer = pygame.mixer.get_init()
        if not mixer or generation != self._generation:
            return
        rate, _, channels = mixer
        wave = render(phrase, rate, self._rng) * level * self._volume
        frames = np.repeat((wave * 32000).astype(np.int16)[:, None], channels, axis=1)
        sound = pygame.mixer.Sound(buffer=frames.tobytes())
        with self._lock:
            if generation == self._generation:
                pygame.mixer.Channel(channel).play(sound)
