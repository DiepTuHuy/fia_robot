"""Diễn xuất: giữ cho Fia luôn cử động như một con vật, không đứng yên ở một dáng.

Mỗi cảm xúc thuộc một phong cách. Phong cách có nhiều nhịp (dáng biến tấu quanh
dáng chính) và cử chỉ (gật, lắc, nhún, thở dài...). Người diễn chọn ngẫu nhiên
nhịp kế tiếp sau mỗi quãng ngẫu nhiên, nên không có hai lần giống hệt nhau.
"""
import math
from dataclasses import dataclass


def both(**deltas):
    """Biến tấu áp cho cả hai mắt."""
    return {side + name: value for name, value in deltas.items() for side in ("l_", "r_")}


BEATS = {
    "rest": {},
    "left": {"x": -13, "tilt": -0.05, "l_w": -2, "r_w": 1.5},
    "right": {"x": 13, "tilt": 0.05, "r_w": -2, "l_w": 1.5},
    "up": {"y": -9, "mouth_x": 2},
    "down": {"y": 9, **both(top=0.06)},
    "tilt_l": {"tilt": -0.15, "x": -5, "r_h": 2},
    "tilt_r": {"tilt": 0.15, "x": 5, "l_h": 2},
    "lean": {"zoom": 0.13, "y": 3},
    "back": {"zoom": -0.1, "y": -4},
    "wide": both(w=3, h=6),
    "squint": both(bot=0.13, top=0.09),
    "lids": both(top=0.17),
    "brow_l": {"l_top": 0.2, "r_h": 4, "r_dy": -3, "tilt": -0.04},
    "brow_r": {"r_top": 0.2, "l_h": 4, "l_dy": -3, "tilt": 0.04},
    "peek": {**both(bot=-0.36, bot_c=-0.45), "mouth_w": 2},
    "peek_l": {"l_bot": -0.42, "l_bot_c": -0.5, "tilt": 0.07},
    "peek_r": {"r_bot": -0.42, "r_bot_c": -0.5, "tilt": -0.07},
    "smile": {"mouth_w": 5, "mouth_c": 3, **both(bot=0.05)},
    "gasp": {"mouth_open": 6, **both(h=3)},
    "tuck": {"y": 14, "squash": 0.05, **both(top=0.08)},
    "shut": both(h=-45),
    "lip": {"mouth_x": 9, "mouth_w": -3},
}


@dataclass(frozen=True)
class Style:
    beats: tuple
    gestures: tuple
    hold: tuple             # thời gian giữ một nhịp (giây)
    gesture_chance: float
    gaze: float             # mắt đảo nhiều hay ít


STYLES = {
    "joy": Style(("rest", "smile", "peek", "tilt_l", "tilt_r", "lean", "left", "right", "up"),
                 ("hop", "wiggle", "nod", "bounce"), (0.6, 1.5), 0.5, 0.4),
    "soft": Style(("rest", "tilt_l", "tilt_r", "lean", "down", "smile", "left", "right"),
                  ("sigh", "wiggle", "nod"), (0.9, 2.2), 0.35, 0.4),
    "sad": Style(("rest", "down", "left", "right", "lids", "shut", "up", "tuck"),
                 ("sigh", "shake", "sniff"), (1.0, 2.4), 0.45, 0.6),
    "anger": Style(("rest", "lean", "squint", "left", "right", "tilt_l", "tilt_r", "brow_l", "tuck"),
                   ("shake", "stomp", "huff"), (0.6, 1.6), 0.5, 0.3),
    "fear": Style(("rest", "left", "right", "wide", "back", "tuck", "squint", "up"),
                  ("shiver", "jump", "duck"), (0.35, 1.1), 0.45, 1.2),
    "calm": Style(("rest", "left", "right", "up", "down", "tilt_l", "tilt_r", "brow_l", "squint", "lean"),
                  ("nod", "look_around", "sigh", "wiggle"), (1.1, 2.8), 0.35, 1.0),
    "think": Style(("rest", "up", "left", "right", "brow_l", "brow_r", "squint", "lip", "tilt_r"),
                   ("nod", "shake", "look_around"), (0.7, 1.8), 0.3, 0.8),
    "sleepy": Style(("rest", "lids", "down", "tilt_l", "tilt_r", "tuck"),
                    ("sigh", "nod"), (1.5, 3.2), 0.35, 0.2),
    "silly": Style(("rest", "tilt_l", "tilt_r", "wide", "lean", "brow_l", "brow_r", "left", "right",
                    "gasp"),
                   ("hop", "wiggle", "bounce", "shake"), (0.4, 1.2), 0.5, 0.8),
}


def _envelope(p):
    return math.sin(math.pi * p) ** 0.7


# Cử chỉ: thời lượng và hàm theo tiến độ 0-1, trả về {thông số Offset: giá trị}
GESTURES = {
    "hop": (0.55, lambda p: {"y": -20 * math.sin(math.pi * p),
                             "squash": 0.13 * math.cos(math.tau * p) * _envelope(p)}),
    "bounce": (0.9, lambda p: {"y": -13 * abs(math.sin(math.tau * p)) * (1 - 0.5 * p),
                               "squash": 0.1 * math.cos(2 * math.tau * p) * _envelope(p)}),
    "nod": (0.75, lambda p: {"y": 9 * math.sin(2 * math.tau * p) * _envelope(p),
                             "close": 0.25 * _envelope(p)}),
    "shake": (0.7, lambda p: {"x": 11 * math.sin(2.5 * math.tau * p) * _envelope(p),
                              "tilt": 0.05 * math.sin(2.5 * math.tau * p) * _envelope(p)}),
    "wiggle": (0.9, lambda p: {"tilt": 0.17 * math.sin(2.5 * math.tau * p) * _envelope(p),
                               "x": 4 * math.sin(2.5 * math.tau * p) * _envelope(p)}),
    "sigh": (1.7, lambda p: {"y": -7 * math.sin(math.tau * p) * (1 + (p > 0.5)),
                             "squash": 0.09 * -math.sin(math.tau * p),
                             "close": 0.8 * max(0.0, math.sin(math.tau * p - 2.4)),
                             "mouth_open": 4 * max(0.0, -math.sin(math.tau * p))}),
    "sniff": (0.6, lambda p: {"y": -5 * abs(math.sin(math.tau * p)), "close": 0.35 * _envelope(p)}),
    "stomp": (0.5, lambda p: {"y": 12 * math.sin(math.pi * p) ** 3, "zoom": 0.08 * _envelope(p),
                              "squash": 0.12 * math.sin(math.pi * p) ** 3}),
    "huff": (0.8, lambda p: {"zoom": 0.12 * math.sin(math.pi * p) ** 2, "y": -5 * _envelope(p),
                             "squash": -0.06 * _envelope(p)}),
    "shiver": (0.6, lambda p: {"x": 5 * math.sin(p * 62) * _envelope(p)}),
    "jump": (0.45, lambda p: {"y": -22 * math.sin(math.pi * p), "zoom": -0.06 * _envelope(p),
                              "squash": -0.14 * _envelope(p)}),
    "duck": (0.9, lambda p: {"y": 24 * _envelope(p), "squash": 0.14 * _envelope(p)}),
    "look_around": (1.8, lambda p: {"x": 20 * math.sin(math.tau * p) * _envelope(p),
                                    "tilt": 0.07 * math.sin(math.tau * p) * _envelope(p)}),
}


def drift(t, seed):
    """Dao động chậm, không lặp lại rõ rệt, khoảng -1 đến 1."""
    return (math.sin(t * 0.73 + seed) + math.sin(t * 1.31 + seed * 2.3) * 0.7
            + math.sin(t * 2.17 + seed * 4.1) * 0.4) / 2.1


class Performer:
    """Chọn nhịp, cử chỉ và tốc độ diễn."""

    def __init__(self, now, rng):
        self._rng = rng
        self._style = STYLES["calm"]
        self._beat_ends = now
        self._gesture = None
        self._gesture_start = 0.0
        self.beat = {}
        self.beat_name = "rest"

    def change(self, now, style):
        """Bắt đầu cảm xúc mới: vào dáng chính trước rồi mới biến tấu."""
        self._style = STYLES[style]
        self.beat, self.beat_name = {}, "rest"
        self._beat_ends = now + self._rng.uniform(0.5, 0.9)
        self._gesture = None

    @property
    def gaze(self):
        return self._style.gaze

    def update(self, now, own_beats):
        """own_beats: các dáng riêng của cảm xúc, được chọn thường xuyên hơn."""
        if now < self._beat_ends:
            return
        choices = {name: BEATS[name] for name in self._style.beats}
        choices.update({f"own{i}": beat for i, beat in enumerate(own_beats)})
        names = [n for n in choices if n != self.beat_name]
        weights = [3 if n.startswith("own") else 1 for n in names]
        self.beat_name = self._rng.choices(names, weights)[0]
        self.beat = choices[self.beat_name]
        low, high = self._style.hold
        hold = self._rng.uniform(low, high)
        self._beat_ends = now + (min(hold, 0.7) if self.beat_name == "shut" else hold)
        if self._gesture is None and self._rng.random() < self._style.gesture_chance:
            self._gesture = self._rng.choice(self._style.gestures)
            self._gesture_start = now

    def gesture(self, now):
        if self._gesture is None:
            return {}
        seconds, move = GESTURES[self._gesture]
        progress = (now - self._gesture_start) / seconds
        if progress >= 1:
            self._gesture = None
            return {}
        return move(max(0.0, progress))
