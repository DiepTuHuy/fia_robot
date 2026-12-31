"""Quyết định Fia đang có cảm xúc gì, từ hội thoại, camera, nhạc và lúc rảnh."""
import random
import threading

from fia.emotion import Emotion
from fia.log import log

REPLY_HOLD_SECONDS = 4.0    # Giữ cảm xúc sau khi nói xong
VISION_HOLD_SECONDS = 7.0   # Vui -> bình thường, sợ -> buồn
SAD_SECONDS = 12.0          # Buồn vì không thấy ai -> bình thường

# Rảnh rỗi: thỉnh thoảng tự diễn một cảm xúc, lâu hơn thì chán rồi ngủ
IDLE_ACTS = (Emotion.CURIOUS, Emotion.WINK, Emotion.HAPPY, Emotion.PROUD, Emotion.COOL,
             Emotion.AWE, Emotion.SHY)
ACT_INTERVAL = (9.0, 18.0)
ACT_SECONDS = 3.0
BORED_AFTER, SLEEPY_AFTER, SLEEP_AFTER = 90.0, 105.0, 120.0


class Mood:
    """Luồng hội thoại ghi, vòng lặp chính đọc."""

    def __init__(self, rng=None):
        self._lock = threading.Lock()
        self._rng = rng or random.Random()
        self._emotion = Emotion.IDLE    # từ hội thoại và camera
        self._ambient = Emotion.IDLE    # từ nhạc và lúc rảnh, dùng khi _emotion là IDLE
        self._from_reply = False
        self._reply_time = 0.0
        self._face_seen = False
        self._vision_time = 0.0
        self._idle_since = None
        self._act_at = 0.0
        self._act = Emotion.IDLE

    @property
    def emotion(self):
        with self._lock:
            return self._ambient if self._emotion == Emotion.IDLE else self._emotion

    def reset(self):
        with self._lock:
            self._emotion = self._ambient = Emotion.IDLE
            self._from_reply = False
            self._idle_since = None

    def set_from_reply(self, emotion, now):
        with self._lock:
            self._emotion = emotion
            self._ambient = Emotion.IDLE
            self._from_reply = True
            self._reply_time = now

    def update(self, now, face_detected, busy, speaking, music=False):
        with self._lock:
            self._ambient = self._update_ambient(now, busy or speaking, music)
            if self._from_reply and speaking:
                self._reply_time = now
            if busy:
                return
            if self._from_reply:
                if now - self._reply_time < REPLY_HOLD_SECONDS:
                    return
                self._emotion = Emotion.IDLE
                self._from_reply = False
            self._react_to_face(now, face_detected)

    def _react_to_face(self, now, face_detected):
        if face_detected != self._face_seen:
            self._face_seen = face_detected
            self._vision_time = now
            log("VISION", "Thấy khuôn mặt" if face_detected else "Mất dấu khuôn mặt")
            if face_detected:
                self._emotion = Emotion.HAPPY
            elif self._ambient != Emotion.SLEEP:  # Đang ngủ thì không biết ai rời đi
                self._emotion = Emotion.SCARE
            return
        elapsed = now - self._vision_time
        if self._emotion == Emotion.HAPPY and elapsed > VISION_HOLD_SECONDS:
            self._emotion = Emotion.IDLE
        elif self._emotion == Emotion.SCARE and elapsed > VISION_HOLD_SECONDS:
            self._emotion = Emotion.SAD
        elif self._emotion == Emotion.SAD and elapsed > VISION_HOLD_SECONDS + SAD_SECONDS:
            self._emotion = Emotion.IDLE

    def _update_ambient(self, now, active, music):
        if active or self._emotion != Emotion.IDLE:
            self._idle_since = None
            return Emotion.IDLE
        if music:
            self._idle_since = None
            return Emotion.MUSIC
        if self._idle_since is None:
            self._idle_since = now
            self._schedule_act(now)

        idle = now - self._idle_since
        if idle >= SLEEP_AFTER:
            return Emotion.SLEEP
        if idle >= SLEEPY_AFTER:
            return Emotion.SLEEPY
        if idle >= BORED_AFTER:
            return Emotion.BORED
        if now >= self._act_at + ACT_SECONDS:
            self._schedule_act(now)
        return self._act if now >= self._act_at else Emotion.IDLE

    def _schedule_act(self, now):
        self._act_at = now + self._rng.uniform(*ACT_INTERVAL)
        self._act = self._rng.choice([e for e in IDLE_ACTS if e != self._act])
