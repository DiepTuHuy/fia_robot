"""Hình dáng và chuyển động của từng cảm xúc.

Thông số một mắt (đơn vị theo khung 240x240):
  w, h        nửa chiều rộng, nửa chiều cao
  p           độ vuông: 2 là tròn, lớn hơn thì vuông dần
  rot         góc xoay (radian), đối xứng hai mắt
  top, bot    mí trên, mí dưới che bao nhiêu phần (0-1)
  top_s, bot_s  độ nghiêng mí; dương là phía mũi thấp hơn
  top_c, bot_c  độ cong mí
  dx, dy      dịch riêng từng mắt
Thông số chung:
  x, y        vị trí hai mắt; gap: khoảng cách từ giữa mặt tới tâm mắt
  heart, star, cross, spiral   biến mắt thành hình khác (0-1)
  shine       đốm sáng trong mắt; blink: có chớp mắt không
  r, g, b     màu mắt
  mouth, mouth_w, mouth_open, mouth_c, mouth_wave, mouth_x   miệng; mouth_c dương là cười
"""
import math
from dataclasses import dataclass, field

from fia.emotion import Emotion

EYE_FIELDS = ("w", "h", "p", "rot", "top", "top_s", "top_c", "bot", "bot_s", "bot_c", "dx", "dy")
EYE_DEFAULT = dict(w=30, h=30, p=2.2, rot=0, top=0, top_s=0, top_c=0,
                   bot=0, bot_s=0, bot_c=0, dx=0, dy=0)
FACE_DEFAULT = dict(x=0, y=0, gap=47, heart=0, star=0, cross=0, spiral=0, shine=0, blink=1,
                    r=255, g=255, b=255,
                    mouth=0, mouth_w=10, mouth_open=0, mouth_c=0, mouth_wave=0, mouth_x=0)
FACE_FIELDS = tuple(FACE_DEFAULT)
FIELDS = tuple(f"l_{f}" for f in EYE_FIELDS) + tuple(f"r_{f}" for f in EYE_FIELDS) + FACE_FIELDS

WHITE = (255, 255, 255)
YELLOW = (255, 214, 74)
PINK = (255, 92, 138)
BLUE = (150, 205, 255)
ORANGE = (255, 138, 66)
RED = (255, 62, 48)
GREEN = (150, 226, 120)


@dataclass(frozen=True)
class Offset:
    """Chuyển động cộng thêm lên hình dáng, tại một thời điểm."""
    x: float = 0.0
    y: float = 0.0
    tilt: float = 0.0      # nghiêng cả khuôn mặt (radian)
    zoom: float = 0.0      # phóng to thêm
    squash: float = 0.0    # dương: dẹt xuống
    close: float = 0.0     # 0-1, khép mắt
    mouth_open: float = 0.0


@dataclass(frozen=True)
class Expression:
    values: tuple
    motion: object
    props: tuple = field(default=())


def _wave(t, period, phase=0.0):
    return math.sin(math.tau * (t / period + phase))


def _hop(t, period):
    return abs(math.sin(math.pi * t / period))


def _tremble(t, size):
    return Offset(x=size * math.sin(t * 71) * math.sin(t * 13), y=size * 0.6 * math.sin(t * 83))


def _still(t):
    return Offset(y=1.6 * _wave(t, 4.0), zoom=0.008 * _wave(t, 4.0, 0.25))


def _expression(color=WHITE, eyes=None, left=None, right=None, motion=_still, props=(), **face):
    eyes = eyes or {}
    values = {}
    for prefix, own in (("l_", left or {}), ("r_", right or {})):
        merged = {**EYE_DEFAULT, **eyes, **own}
        values.update({prefix + name: value for name, value in merged.items()})
    values.update(FACE_DEFAULT)
    values.update(zip("rgb", color))
    values.update(face)
    unknown = set(values) - set(FIELDS)
    if unknown:
        raise ValueError(f"Thông số lạ: {unknown}")
    return Expression(tuple(float(values[f]) for f in FIELDS), motion, tuple(props))


SMILE_EYES = dict(w=30, h=30, bot=0.5, bot_c=0.62)
CLOSED_EYES = dict(w=29, h=19, p=1.7, top=0.5, top_c=0.9)


def _sleepy(t):
    # Mí mắt sụp dần rồi giật mình mở ra
    phase = (t % 4.2) / 4.2
    droop = min(1.0, phase / 0.82) ** 2 if phase < 0.86 else 1 - (phase - 0.86) / 0.14
    return Offset(y=9 * droop, close=0.75 * droop, tilt=0.07 * droop)


def _laugh(t):
    return Offset(y=-6 * _hop(t, 0.22), tilt=0.05 * _wave(t, 1.3), mouth_open=4 * _hop(t, 0.22))


def _heartbeat(t):
    beat = t % 1.0
    pulse = math.exp(-((beat - 0.12) / 0.07) ** 2) + 0.7 * math.exp(-((beat - 0.36) / 0.08) ** 2)
    return Offset(zoom=0.14 * pulse, y=1.5 * _wave(t, 3))


def _curious(t):
    side = math.tanh(3 * _wave(t, 3.6))
    return Offset(x=13 * side, tilt=0.12 * side, y=2 * _wave(t, 1.8))


def _bored(t):
    return Offset(x=16 * _wave(t, 5.0), y=3 * _wave(t, 2.5), squash=0.04 * _wave(t, 5.0))


def _dance(t):
    return Offset(x=9 * _wave(t, 1.2), y=-9 * _hop(t, 0.6), tilt=0.16 * _wave(t, 1.2),
                  squash=0.08 * _wave(t, 0.6, 0.25))


def _yes(t):
    return Offset(y=3 * _wave(t, 1.6))


EXPRESSIONS = {
    Emotion.IDLE: _expression(),
    Emotion.HAPPY: _expression(
        eyes=SMILE_EYES, y=-8, mouth=1, mouth_w=11, mouth_c=6, blink=0,
        motion=lambda t: Offset(y=-7 * _hop(t, 0.55), squash=0.06 * _wave(t, 0.55, 0.25))),
    Emotion.LAUGH: _expression(
        eyes=dict(w=27, h=24), cross=1, y=-12, mouth=1, mouth_w=19, mouth_c=3, mouth_open=15,
        blink=0, motion=_laugh, props=("joy",)),
    Emotion.EXCITED: _expression(
        YELLOW, eyes=dict(w=37, h=37), star=1, y=-8, mouth=1, mouth_w=13, mouth_c=3,
        mouth_open=8, blink=0, props=("sparkles",),
        motion=lambda t: Offset(y=-11 * _hop(t, 0.42), tilt=0.07 * _wave(t, 0.84))),
    Emotion.LOVE: _expression(
        PINK, eyes=dict(w=36, h=35), heart=1, y=-4, mouth=1, mouth_w=8, mouth_c=5, blink=0,
        motion=_heartbeat, props=("hearts",)),
    Emotion.SHY: _expression(
        eyes=dict(w=23, h=23, bot=0.18, bot_c=0.2), x=-9, y=6, gap=43, mouth=1, mouth_w=7,
        mouth_wave=1.6, mouth_x=-8, props=("blush",),
        motion=lambda t: Offset(x=5 * _wave(t, 2.4), tilt=0.06 * _wave(t, 2.4))),
    Emotion.PROUD: _expression(
        eyes=dict(CLOSED_EYES, rot=-0.12), y=-12, mouth=1, mouth_w=13, mouth_c=5, blink=0,
        motion=lambda t: Offset(y=-3 + 3 * _wave(t, 2.2), tilt=-0.05), props=("sparkles",)),
    Emotion.WINK: _expression(
        left=dict(w=32, h=32), right=SMILE_EYES, y=-8, mouth=1, mouth_w=12, mouth_c=6,
        mouth_x=5, motion=lambda t: Offset(tilt=0.09 + 0.02 * _wave(t, 1.4))),
    Emotion.SAD: _expression(
        BLUE, eyes=dict(w=29, h=27, top=0.3, top_s=-0.55, top_c=-0.1), y=2, mouth=1,
        mouth_w=10, mouth_c=-5, motion=lambda t: Offset(y=3 * _wave(t, 3.6), x=2 * _wave(t, 7))),
    Emotion.CRY: _expression(
        BLUE, eyes=dict(w=29, h=25, top=0.36, top_s=-0.62), y=-14, mouth=1, mouth_w=13,
        mouth_c=-7, mouth_open=6, mouth_wave=1.0, blink=0, props=("tears",),
        motion=lambda t: Offset(y=2.5 * _hop(t, 0.3), x=1.2 * _wave(t, 0.23))),
    Emotion.SCARE: _expression(
        eyes=dict(w=17, h=20), gap=40, y=-6, mouth=1, mouth_w=14, mouth_wave=3.0, blink=0,
        props=("sweat",), motion=lambda t: _tremble(t, 3.4)),
    Emotion.SURPRISED: _expression(
        eyes=dict(w=32, h=39), gap=50, y=-10, mouth=1, mouth_w=5, mouth_c=-5, mouth_open=13,
        props=("exclaim",), motion=lambda t: Offset(zoom=0.03 * _wave(t, 0.9))),
    Emotion.ANGRY: _expression(
        ORANGE, eyes=dict(w=31, h=27, top=0.33, top_s=0.6), y=0, gap=44, mouth=1, mouth_w=11,
        mouth_c=-4, props=("vein",),
        motion=lambda t: Offset(x=1.4 * _wave(t, 0.16), y=1.5 * _wave(t, 2.0))),
    Emotion.FURIOUS: _expression(
        RED, eyes=dict(w=33, h=27, top=0.42, top_s=0.78, bot=0.08), y=-2, gap=43, mouth=1,
        mouth_w=17, mouth_c=-5, mouth_open=7, blink=0, props=("steam",),
        motion=lambda t: _tremble(t, 2.6)),
    Emotion.DISDAIN: _expression(
        eyes=dict(w=30, h=27, top=0.5, bot=0.06), right=dict(top=0.36, top_s=-0.12, dy=-4),
        x=14, y=-4, mouth=1, mouth_w=11, mouth_c=-1.5, mouth_x=8,
        motion=lambda t: Offset(x=2 * _wave(t, 4), y=1 * _wave(t, 3))),
    Emotion.CONFUSED: _expression(
        left=dict(w=33, h=35), right=dict(w=26, h=22, top=0.28, dy=5), y=-4, mouth=1,
        mouth_w=10, mouth_wave=2.0, props=("question",),
        motion=lambda t: Offset(tilt=0.13 * math.tanh(2 * _wave(t, 3)), y=2 * _wave(t, 1.5))),
    Emotion.CURIOUS: _expression(
        left=dict(w=34, h=36), right=dict(w=28, h=29), y=-2, motion=_curious),
    Emotion.THINKING: _expression(
        eyes=dict(w=27, h=26, bot=0.12), right=dict(top=0.2), x=12, y=-18, mouth=1, mouth_w=7,
        mouth_c=-1, mouth_x=14, props=("dots",),
        motion=lambda t: Offset(x=5 * _wave(t, 3.2), tilt=0.05)),
    Emotion.BORED: _expression(
        eyes=dict(w=30, h=26, top=0.52), y=6, mouth=1, mouth_w=10, mouth_c=-1, motion=_bored),
    Emotion.SLEEPY: _expression(
        eyes=dict(w=30, h=24, top=0.42, top_c=0.12), y=2, mouth=1, mouth_w=5, mouth_open=3,
        blink=0, motion=_sleepy),
    Emotion.SLEEP: _expression(
        eyes=CLOSED_EYES, y=6, mouth=1, mouth_w=4, mouth_open=3, blink=0, props=("zzz",),
        motion=lambda t: Offset(y=4 * _wave(t, 3.6), zoom=0.03 * _wave(t, 3.6, 0.25),
                                mouth_open=2 * _wave(t, 3.6))),
    Emotion.DIZZY: _expression(
        eyes=dict(w=31, h=31), spiral=1, y=-2, mouth=1, mouth_w=13, mouth_wave=3.4, blink=0,
        props=("orbit",),
        motion=lambda t: Offset(x=8 * _wave(t, 1.9), y=5 * _wave(t, 1.9, 0.25),
                                tilt=0.13 * _wave(t, 1.9))),
    Emotion.SICK: _expression(
        GREEN, eyes=dict(w=28, h=24, top=0.42, top_s=-0.28, bot=0.08), y=0, mouth=1, mouth_w=14,
        mouth_wave=2.6, props=("sweat",),
        motion=lambda t: Offset(x=4 * _wave(t, 3.1), y=3 * _wave(t, 2.3), tilt=0.05 * _wave(t, 3.1))),
    Emotion.COOL: _expression(
        eyes=dict(w=20, h=8), y=-12, mouth=1, mouth_w=13, mouth_c=5, mouth_x=6, blink=0,
        props=("glasses",), motion=lambda t: Offset(y=3 * _wave(t, 1.6), tilt=-0.05)),
    Emotion.MUSIC: _expression(
        eyes=SMILE_EYES, y=-4, mouth=1, mouth_w=9, mouth_c=5, blink=0, motion=_dance,
        props=("notes",)),
    Emotion.AWE: _expression(
        eyes=dict(w=36, h=39), gap=49, y=-8, shine=1, mouth=1, mouth_w=5, mouth_c=0,
        mouth_open=6, props=("sparkles",), motion=_yes),
}
