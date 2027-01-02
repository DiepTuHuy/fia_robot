"""Quyết định khi nào Fia kêu. Kêu khi đổi cảm xúc, rồi thỉnh thoảng kêu lại."""
import math
import random

from fia.emotion import Emotion
from fia.services.sound_bank import CUES

AGAIN = (3.5, 8.0)          # Giây giữa hai tiếng kêu của cùng một cảm xúc
AGAIN_IDLE = (12.0, 30.0)
QUIETER = 0.82              # Mỗi lần kêu lại thì nhỏ hơn một chút
QUIETEST = 0.45


class Vocalizer:
    def __init__(self, sounds, rng=None):
        self._sounds = sounds
        self._rng = rng or random.Random()
        self._emotion = None
        self._again_at = 0.0
        self._level = 1.0
        self._beats = ()
        self._allowed = True

    def update(self, now, clock, emotion, allowed=True):
        """clock: đồng hồ diễn của khuôn mặt, để tiếng khớp với hình.

        allowed: False khi Fia đang nghe, đang nói hoặc có nhạc.
        """
        if not allowed:
            if self._allowed:
                self._sounds.stop()
            self._allowed = False
            self._emotion = emotion     # Hết bận thì không kêu bù
            self._schedule(now)
            self._beats = self._count_beats(clock)
            return
        self._allowed = True
        if emotion != self._emotion:
            if self._emotion is not None:
                self._sounds.stop()
            first = self._emotion is None
            self._emotion = emotion
            self._level = 1.0
            self._beats = self._count_beats(clock)
            self._schedule(now)
            if emotion != Emotion.IDLE and not first:
                self._sounds.voice(emotion, self._level)
            return
        if now >= self._again_at:
            self._level = max(QUIETEST, self._level * QUIETER)
            self._sounds.voice(emotion, self._level)
            self._schedule(now)
        beats = self._count_beats(clock)
        for index, (before, after) in enumerate(zip(self._beats, beats)):
            if after > before:
                self._sounds.cue(emotion, index, self._level)
        self._beats = beats

    def _schedule(self, now):
        self._again_at = now + self._rng.uniform(*(AGAIN_IDLE if self._emotion == Emotion.IDLE else AGAIN))

    def _count_beats(self, clock):
        return tuple(math.floor((clock - cue.offset) / cue.period) for cue in CUES.get(self._emotion, ()))
