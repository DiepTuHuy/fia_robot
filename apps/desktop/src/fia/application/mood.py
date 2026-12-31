"""Quyết định Fia đang có cảm xúc gì, từ hội thoại, cái chạm, camera, nhạc và lúc rảnh."""
import random
import threading

from fia.emotion import Emotion, Touch
from fia.log import log

REPLY_HOLD_SECONDS = 4.0    # Giữ cảm xúc sau khi nói xong
VISION_HOLD_SECONDS = 7.0   # Vui -> bình thường, sợ -> buồn
SAD_SECONDS = 12.0          # Buồn vì không thấy ai -> bình thường

# Rảnh rỗi: tự sinh hoạt như thú cưng, mỗi chuỗi diễn lần lượt từng cảm xúc
ROUTINES = (
    ("hungry", "eating", "eating", "full"), ("thirsty", "drinking", "relieved"),
    ("curious", "butterfly", "butterfly", "happy"), ("searching", "idea", "proud"),
    ("reading", "reading", "enlightened"), ("gaming", "gaming", "victory"),
    ("gaming", "impatient", "pout"), ("football", "football", "tired"),
    ("workout", "workout", "proud"), ("daydream", "stargazing"), ("bubbles", "bubbles", "giggle"),
    ("whistle", "music"), ("singing", "singing", "grateful"), ("sneeze", "sneeze", "awkward"),
    ("hiccup", "hiccup", "embarrassed"), ("suspicious", "startled", "relieved"),
    ("spooked", "scare", "relieved"), ("cat",), ("bunny",), ("frog",), ("chick",), ("dog",),
    ("cool", "wink"), ("silly", "laugh"), ("mischief", "playful"), ("selfie", "cute"),
    ("lonely", "miss_you"), ("spring", "content"), ("balloon", "excited"), ("meditate",),
)
ACT_INTERVAL = (5.0, 12.0)
ACT_SECONDS = 4.5

# Phản ứng khi được chạm. Chọc nhiều thì bực dần rồi giận
PET_LEVELS = ("petted", "petted", "cuddle", "love")
POKE_LEVELS = ("surprised", "giggle", "playful", "annoyed", "angry", "pout")
WOKEN = "grumpy"
STROKE_SECONDS, POKE_SECONDS, SHAKE_SECONDS = 2.0, 2.5, 4.0
PET_LEVEL_SECONDS = 4.0     # Vuốt lâu chừng này thì thích hơn một bậc
FORGET_SECONDS = 9.0
BORED_AFTER, YAWN_AFTER, SLEEPY_AFTER, SLEEP_AFTER = 150.0, 165.0, 172.0, 185.0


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
        self._routine = ()
        self._touch = None              # phản ứng với cái chạm, thắng mọi cảm xúc khác
        self._touch_ends = 0.0
        self._last_touch = -FORGET_SECONDS
        self._pokes = 0
        self._petting_since = None

    @property
    def emotion(self):
        with self._lock:
            if self._touch:
                return self._touch
            return self._ambient if self._emotion == Emotion.IDLE else self._emotion

    def touch(self, kind, now):
        """Chủ vuốt ve, chọc hoặc lắc Fia."""
        with self._lock:
            asleep = self._ambient == Emotion.SLEEP and self._touch is None
            if now - self._last_touch > FORGET_SECONDS:
                self._pokes, self._petting_since = 0, None
            self._last_touch = now
            self._idle_since = None
            self._ambient = Emotion.IDLE
            if kind == Touch.STROKE:
                self._pokes = 0         # Vuốt ve thì hết giận
                if self._petting_since is None:
                    self._petting_since = now
                level = int((now - self._petting_since) / PET_LEVEL_SECONDS)
                reaction, seconds = PET_LEVELS[min(level, len(PET_LEVELS) - 1)], STROKE_SECONDS
            elif kind == Touch.SHAKE:
                reaction, seconds = Emotion.DIZZY, SHAKE_SECONDS
            else:
                self._petting_since = None
                reaction = WOKEN if asleep else POKE_LEVELS[min(self._pokes, len(POKE_LEVELS) - 1)]
                self._pokes += 1
                seconds = POKE_SECONDS
            self._touch, self._touch_ends = reaction, now + seconds

    def reset(self):
        with self._lock:
            self._emotion = self._ambient = Emotion.IDLE
            self._touch = None
            self._from_reply = False
            self._idle_since = None

    def set_from_reply(self, emotion, now):
        with self._lock:
            self._emotion = emotion
            self._ambient = Emotion.IDLE
            self._touch = None
            self._from_reply = True
            self._reply_time = now

    def update(self, now, face_detected, busy, speaking, music=False):
        with self._lock:
            if self._touch and now >= self._touch_ends:
                self._touch = None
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
        if active or self._touch or self._emotion != Emotion.IDLE:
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
        if idle >= YAWN_AFTER:
            return Emotion.YAWN
        if idle >= BORED_AFTER:
            return Emotion.BORED
        step = int((now - self._act_at) // ACT_SECONDS)
        if step >= len(self._routine):
            self._schedule_act(now)
            step = -1
        return self._routine[step] if step >= 0 else Emotion.IDLE

    def _schedule_act(self, now):
        self._act_at = now + self._rng.uniform(*ACT_INTERVAL)
        self._routine = self._rng.choice([r for r in ROUTINES if r != self._routine])
