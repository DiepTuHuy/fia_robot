"""Quyết định Fia đang có cảm xúc gì, từ hội thoại và từ camera."""
import threading

from fia.emotion import Emotion
from fia.log import log

REPLY_HOLD_SECONDS = 4.0    # Giữ cảm xúc sau khi nói xong
VISION_HOLD_SECONDS = 7.0   # Vui -> bình thường, sợ -> buồn


class Mood:
    """Luồng hội thoại ghi, vòng lặp chính đọc."""

    def __init__(self):
        self._lock = threading.Lock()
        self._emotion = Emotion.IDLE
        self._from_reply = False
        self._reply_time = 0.0
        self._face_seen = False
        self._vision_time = 0.0

    @property
    def emotion(self):
        with self._lock:
            return self._emotion

    def reset(self):
        with self._lock:
            self._emotion = Emotion.IDLE
            self._from_reply = False

    def set_from_reply(self, emotion, now):
        with self._lock:
            self._emotion = emotion
            self._from_reply = True
            self._reply_time = now

    def update(self, now, face_detected, busy, speaking):
        with self._lock:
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
            self._emotion = Emotion.HAPPY if face_detected else Emotion.SCARE
            log("VISION", "Thấy khuôn mặt" if face_detected else "Mất dấu khuôn mặt")
        elif now - self._vision_time > VISION_HOLD_SECONDS:
            if face_detected and self._emotion == Emotion.HAPPY:
                self._emotion = Emotion.IDLE
            elif not face_detected and self._emotion == Emotion.SCARE:
                self._emotion = Emotion.SAD
