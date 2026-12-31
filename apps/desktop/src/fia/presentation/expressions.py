"""Hình dáng, chuyển động và phong cách diễn của từng cảm xúc.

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
  tilt, zoom, squash   nghiêng, phóng to, dẹt cả khuôn mặt
  heart, star, cross, spiral, ex   biến mắt thành hình khác (0-1)
  shine       đốm sáng trong mắt; blink: có chớp mắt không
  r, g, b     màu mắt
  mouth, mouth_w, mouth_open, mouth_c, mouth_wave, mouth_x   miệng; mouth_c dương là cười
"""
import math
from dataclasses import dataclass

EYE_FIELDS = ("w", "h", "p", "rot", "top", "top_s", "top_c", "bot", "bot_s", "bot_c", "dx", "dy")
EYE_DEFAULT = dict(w=30, h=30, p=2.2, rot=0, top=0, top_s=0, top_c=0,
                   bot=0, bot_s=0, bot_c=0, dx=0, dy=0)
FACE_DEFAULT = dict(x=0, y=0, gap=47, tilt=0, zoom=0, squash=0,
                    heart=0, star=0, cross=0, spiral=0, ex=0, shine=0, blink=1,
                    r=255, g=255, b=255,
                    mouth=0, mouth_w=10, mouth_open=0, mouth_c=0, mouth_wave=0, mouth_x=0)
FACE_FIELDS = tuple(FACE_DEFAULT)
FIELDS = tuple(f"l_{f}" for f in EYE_FIELDS) + tuple(f"r_{f}" for f in EYE_FIELDS) + FACE_FIELDS

WHITE = (255, 255, 255)
YELLOW = (255, 214, 74)
PINK = (255, 92, 138)
ROSE = (255, 176, 200)
BLUE = (150, 205, 255)
ICE = (190, 232, 255)
ORANGE = (255, 138, 66)
RED = (255, 62, 48)
GREEN = (150, 226, 120)
PURPLE = (190, 150, 255)
LIME = (120, 255, 140)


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
    props: tuple
    style: str      # xem STYLES trong acting.py
    beats: tuple    # dáng biến tấu riêng, cộng thêm vào values


def _wave(t, period, phase=0.0):
    return math.sin(math.tau * (t / period + phase))


def _hop(t, period):
    return abs(math.sin(math.pi * t / period))


# --- Chuyển động nền -------------------------------------------------------

def breathe(t):
    return Offset(y=2.4 * _wave(t, 3.6), zoom=0.014 * _wave(t, 3.6, 0.25), squash=0.012 * _wave(t, 3.6, 0.5))


def bouncy(period=0.55, height=7, sway=0.05):
    return lambda t: Offset(y=-height * _hop(t, period), squash=0.07 * _wave(t, period, 0.25),
                            tilt=sway * _wave(t, period * 4), x=30 * sway * _wave(t, period * 4))


def sway(period=2.6, size=6, tilt=0.07):
    return lambda t: Offset(x=size * _wave(t, period), tilt=tilt * _wave(t, period, 0.06),
                            y=2 * _wave(t, period / 2), squash=0.02 * _wave(t, period / 2))


def tremble(size, sway_size=2.0):
    return lambda t: Offset(x=size * math.sin(t * 71) * math.sin(t * 13) + sway_size * _wave(t, 1.7),
                            y=size * 0.6 * math.sin(t * 83) + sway_size * 0.5 * _wave(t, 2.3))


def droop(period=3.6, size=4):
    return lambda t: Offset(y=size * _wave(t, period), x=size * 0.6 * _wave(t, period * 1.9),
                            tilt=0.03 * _wave(t, period * 1.9), squash=0.03 * _wave(t, period, 0.2))


def simmer(t):
    return Offset(x=1.6 * _wave(t, 0.17), y=2.2 * _wave(t, 1.6), zoom=0.03 * _wave(t, 1.6),
                  squash=0.03 * _wave(t, 0.8))


def nodding(period=1.1, size=6):
    return lambda t: Offset(y=size * _wave(t, period), tilt=0.03 * _wave(t, period * 2),
                            squash=0.04 * _wave(t, period, 0.25))


def chuckle(period=0.22, size=6):
    return lambda t: Offset(y=-size * _hop(t, period) * (0.55 + 0.45 * _wave(t, 1.9)),
                            tilt=0.07 * _wave(t, 1.3), mouth_open=4 * _hop(t, period))


def heartbeat(t):
    beat = t % 1.0
    pulse = math.exp(-((beat - 0.12) / 0.07) ** 2) + 0.7 * math.exp(-((beat - 0.36) / 0.08) ** 2)
    return Offset(zoom=0.14 * pulse, y=2.5 * _wave(t, 3), tilt=0.05 * _wave(t, 3.4))


def swoon(t):
    return Offset(x=7 * _wave(t, 2.8), y=4 * _wave(t, 1.4), tilt=0.12 * _wave(t, 2.8), zoom=0.03 * _wave(t, 1.4))


def dance(period=1.2):
    return lambda t: Offset(x=9 * _wave(t, period), y=-9 * _hop(t, period / 2), tilt=0.16 * _wave(t, period),
                            squash=0.08 * _wave(t, period / 2, 0.25))


def whirl(t):
    return Offset(x=8 * _wave(t, 1.9), y=5 * _wave(t, 1.9, 0.25), tilt=0.13 * _wave(t, 1.9))


def scanning(period=2.4, size=22):
    return lambda t: Offset(x=size * math.tanh(2.2 * _wave(t, period)), y=2 * _wave(t, period / 2),
                            tilt=0.05 * _wave(t, period))


def chewing(t):
    return Offset(y=2.5 * _wave(t, 0.36), squash=0.05 * _wave(t, 0.36), mouth_open=6 * _hop(t, 0.36),
                  tilt=0.04 * _wave(t, 2.2))


def doze(t):
    # Mí mắt sụp dần rồi giật mình mở ra
    phase = (t % 4.2) / 4.2
    fall = min(1.0, phase / 0.82) ** 2 if phase < 0.86 else 1 - (phase - 0.86) / 0.14
    return Offset(y=11 * fall, close=0.8 * fall, tilt=0.12 * fall)


def slumber(t):
    return Offset(y=5 * _wave(t, 3.6), zoom=0.035 * _wave(t, 3.6, 0.25), tilt=0.03 * _wave(t, 9),
                  squash=0.04 * _wave(t, 3.6, 0.5), mouth_open=2.5 * _wave(t, 3.6))


def yawning(t):
    phase = (t % 4.6) / 4.6
    wide = max(0.0, math.sin(math.pi * min(1.0, phase / 0.62))) ** 1.5 if phase < 0.62 else 0.0
    return Offset(y=-9 * wide, mouth_open=19 * wide, close=0.92 * wide, squash=-0.1 * wide,
                  tilt=0.07 * wide, x=3 * _wave(t, 4.6))


def hiccuping(t):
    phase = t % 1.5
    jolt = math.exp(-((phase - 0.12) / 0.06) ** 2)
    return Offset(y=-17 * jolt + 2 * _wave(t, 3), squash=-0.12 * jolt, mouth_open=7 * jolt)


def sneezing(t):
    phase = t % 2.6
    if phase < 1.3:      # hít vào, ngửa dần
        rise = (phase / 1.3) ** 2
        return Offset(y=-15 * rise, tilt=-0.08 * rise, close=0.55 * rise, mouth_open=6 * rise,
                      x=1.5 * rise * math.sin(t * 40))
    blast = math.exp(-(phase - 1.3) * 5)
    return Offset(y=24 * blast, squash=0.24 * blast, close=min(1.0, 1.5 * blast), mouth_open=8 * blast)


def lifting(t):
    push = 0.5 - 0.5 * math.cos(t * 3.8)
    return Offset(y=6 - 11 * push, squash=0.09 * (1 - push), x=1.2 * push * math.sin(t * 55),
                  close=0.3 * push)


def following_ball(t):
    return Offset(x=16 * math.sin(t * 1.7), y=9 - 20 * abs(math.sin(t * 3.4)), tilt=0.07 * math.sin(t * 1.7))


def following_butterfly(t):
    return Offset(x=19 * math.sin(t * 0.9), y=-7 + 8 * math.sin(t * 2.1), tilt=0.12 * math.sin(t * 0.9))


def singing_out(t):
    voice = abs(math.sin(t * 4.1)) * (0.6 + 0.4 * math.sin(t * 1.3))
    return Offset(x=6 * _wave(t, 1.8), y=-6 * voice, tilt=0.11 * _wave(t, 1.8), mouth_open=10 * voice)


def glitching(t):
    step = int(t * 14)
    kick = math.sin(step * 91.7) * (1 if math.sin(step * 37.1) > 0.45 else 0.12)
    return Offset(x=13 * kick, squash=0.18 * kick, y=2 * _wave(t, 1.3))


def floating(t):
    return Offset(y=-7 + 7 * _wave(t, 3.4), x=3 * _wave(t, 5.1), zoom=0.02 * _wave(t, 3.4))


def reading_lines(t):
    # Mắt quét từng dòng rồi quay lại đầu dòng
    phase = (t % 1.7) / 1.7
    x = -13 + 26 * phase / 0.85 if phase < 0.85 else 13 - 26 * (phase - 0.85) / 0.15
    return Offset(x=x, y=5 + 1.5 * _wave(t, 5))


# --- Dáng mắt dùng chung ---------------------------------------------------

SMILE = dict(w=30, h=30, bot=0.5, bot_c=0.62)
CLOSED = dict(w=29, h=19, p=1.7, top=0.5, top_c=0.9)
PUPPY = dict(w=35, h=37)
SQUEEZED = dict(w=27, h=24)


def _beat(eyes=None, left=None, right=None, **face):
    """Dáng riêng viết theo mức cộng thêm."""
    values = {}
    for prefix, own in (("l_", left or {}), ("r_", right or {})):
        values.update({prefix + k: v for k, v in {**(eyes or {}), **own}.items()})
    return {**values, **face}


# Mắt cong cười mở ra thành mắt tròn, và ngược lại
OPEN_UP = _beat(eyes=dict(bot=-0.5, bot_c=-0.62), mouth_w=2, mouth_open=3)
WINK_L = _beat(left=dict(bot=0.5, bot_c=0.62), tilt=-0.08)
WINK_R = _beat(right=dict(bot=0.5, bot_c=0.62), tilt=0.08)
SMILE_SHUT = _beat(eyes=dict(bot=0.5, bot_c=0.62), y=-4)
MELT = dict(heart=-1, **_beat(eyes=dict(bot=0.5, bot_c=0.62, w=-5, h=-4)))
SWELL = dict(zoom=0.16)
EXPRESSIONS = {}


def _add(name, style, color=WHITE, eyes=None, left=None, right=None, motion=breathe, props=(), beats=(),
         **face):
    values = {}
    for prefix, own in (("l_", left or {}), ("r_", right or {})):
        merged = {**EYE_DEFAULT, **(eyes or {}), **own}
        values.update({prefix + key: value for key, value in merged.items()})
    values.update(FACE_DEFAULT)
    values.update(zip("rgb", color))
    if any(key.startswith("mouth_") for key in face):
        values["mouth"] = 1
    values.update(face)
    unknown = (set(values) | {k for beat in beats for k in beat}) - set(FIELDS)
    if unknown or name in EXPRESSIONS:
        raise ValueError(f"{name}: tên trùng hoặc thông số lạ {unknown}")
    EXPRESSIONS[name] = Expression(tuple(float(values[f]) for f in FIELDS), motion, tuple(props), style,
                                   tuple(beats))


# --- Bình thường -----------------------------------------------------------
_add("idle", "calm", beats=(SMILE_SHUT,))
_add("curious", "calm", left=dict(w=34, h=36), right=dict(w=28, h=29), y=-2, motion=scanning(3.6, 12),
     beats=(_beat(left=dict(w=-6, h=-7), right=dict(w=6, h=7), tilt=0.2), dict(zoom=0.18)))
_add("bored", "sleepy", eyes=dict(h=26, top=0.52), y=6, mouth_w=10, mouth_c=-1, motion=sway(5, 14, 0.03),
     beats=(dict(x=17, y=-7), dict(x=-17, y=5), dict(mouth_x=8, mouth_w=-4)))
_add("content", "soft", eyes=CLOSED, y=-4, mouth_w=11, mouth_c=5, blink=0, motion=sway(3.4, 4, 0.05),
     beats=(_beat(eyes=dict(top=-0.42, top_c=-0.8, h=9)),))
_add("relieved", "soft", eyes=CLOSED, y=2, mouth_w=8, mouth_open=4, blink=0, motion=droop(2.8, 5),
     props=("dust",), beats=(dict(mouth_c=5, mouth_open=-3),))
_add("meditate", "soft", PURPLE, eyes=CLOSED, y=-4, mouth_w=8, mouth_c=2, blink=0, motion=floating,
     props=("incense",), beats=(_beat(left=dict(top=-0.3, top_c=-0.6)),))

# --- Vui -------------------------------------------------------------------
_add("happy", "joy", eyes=SMILE, y=-8, mouth_w=11, mouth_c=6, blink=0, motion=bouncy(0.55, 7),
     beats=(OPEN_UP, dict(mouth_open=8), _beat(left=dict(bot=-0.5, bot_c=-0.62), tilt=0.1)))
_add("giggle", "joy", eyes=dict(SMILE, h=26), y=-4, mouth_w=9, mouth_c=5, mouth_open=4, blink=0,
     motion=chuckle(0.2, 5), props=("blush",), beats=(dict(tilt=0.17, y=6), dict(tilt=-0.17, y=6), OPEN_UP))
_add("laugh", "joy", eyes=SQUEEZED, cross=1, y=-12, mouth_w=19, mouth_c=3, mouth_open=15, blink=0,
     motion=chuckle(0.22, 7), props=("joy",),
     beats=(_beat(eyes=dict(bot=0.5, bot_c=0.62), cross=-1), dict(tilt=0.2, y=-7), dict(tilt=-0.2, y=-7)))
_add("grin", "joy", eyes=dict(SMILE, bot=0.4), y=-12, mouth_w=23, mouth_c=5, mouth_open=11, blink=0,
     motion=bouncy(0.8, 4), props=("teeth",), beats=(OPEN_UP, WINK_L))
_add("beam", "joy", YELLOW, eyes=SMILE, y=-6, mouth_w=16, mouth_c=5, mouth_open=9, blink=0,
     motion=bouncy(0.7, 5), props=("rays",), beats=(OPEN_UP, SWELL))
_add("excited", "joy", YELLOW, eyes=dict(w=37, h=37), star=1, y=-8, mouth_w=13, mouth_c=3, mouth_open=8,
     blink=0, motion=bouncy(0.42, 11, 0.07), props=("sparkles",),
     beats=(SWELL, dict(tilt=0.2), dict(tilt=-0.2), dict(star=-1, **_beat(eyes=dict(bot=0.5, bot_c=0.6, w=-7, h=-7)))))
_add("hyper", "silly", eyes=dict(w=32, h=35), y=-8, mouth_w=16, mouth_c=4, mouth_open=11, blink=0,
     motion=bouncy(0.26, 13, 0.1), props=("speed_lines",), beats=(SMILE_SHUT, dict(x=20), dict(x=-20)))
_add("cheer", "joy", eyes=SMILE, y=-6, mouth_w=17, mouth_c=4, mouth_open=13, blink=0, motion=bouncy(0.46, 13),
     props=("confetti",), beats=(OPEN_UP, SWELL))
_add("celebrate", "joy", YELLOW, eyes=dict(w=34, h=36), y=6, shine=1, mouth_w=13, mouth_c=4, mouth_open=9,
     motion=bouncy(0.6, 8), props=("fireworks",), beats=(SMILE_SHUT, dict(y=-9, x=12), dict(y=-9, x=-12)))
_add("party", "joy", eyes=SMILE, y=2, mouth_w=14, mouth_c=5, mouth_open=7, blink=0, motion=dance(1.0),
     props=("party_hat", "confetti"), beats=(OPEN_UP, WINK_R))
_add("birthday", "joy", eyes=dict(w=32, h=33), y=-20, shine=1, mouth_w=8, mouth_c=4, mouth_open=4,
     motion=sway(2.2, 5), props=("cake", "party_hat"),
     beats=(SMILE_SHUT, _beat(eyes=dict(h=-27), mouth_w=-4, mouth_open=3, zoom=0.08)))
_add("victory", "joy", eyes=SMILE, y=12, mouth_w=15, mouth_c=6, mouth_open=6, blink=0, motion=bouncy(0.6, 8),
     props=("trophy", "confetti"), beats=(OPEN_UP, dict(y=-7)))
_add("proud", "joy", eyes=dict(CLOSED, rot=-0.12), y=-12, tilt=-0.05, mouth_w=13, mouth_c=5, blink=0,
     motion=nodding(2.2, 3), props=("sparkles",),
     beats=(_beat(left=dict(top=-0.35, top_c=-0.7, h=9), tilt=0.06), dict(zoom=0.1, y=-6)))
_add("hopeful", "soft", ICE, eyes=dict(w=33, h=35, top=0.08, top_s=-0.2), y=-14, shine=1, mouth_w=8, mouth_c=4,
     motion=floating, props=("sparkles",), beats=(SMILE_SHUT, dict(y=-9)))
_add("grateful", "soft", ROSE, eyes=CLOSED, y=0, mouth_w=10, mouth_c=5, blink=0, motion=nodding(2.4, 6),
     props=("blush", "hearts"), beats=(_beat(eyes=dict(top=-0.45, top_c=-0.85, h=11), shine=1),))
_add("awe", "joy", eyes=dict(w=36, h=39), gap=49, y=-8, shine=1, mouth_w=5, mouth_open=6,
     motion=sway(2.8, 4), props=("sparkles",), beats=(dict(zoom=0.14), SMILE_SHUT))

# --- Tinh nghịch -----------------------------------------------------------
_add("wink", "joy", left=dict(w=32, h=32), right=SMILE, y=-8, tilt=0.09, mouth_w=12, mouth_c=6, mouth_x=5,
     motion=bouncy(0.9, 4),
     beats=(_beat(right=dict(bot=-0.5, bot_c=-0.62), left=dict(bot=0.5, bot_c=0.62), tilt=-0.18, mouth_x=-10),
            _beat(right=dict(bot=-0.5, bot_c=-0.62), tilt=-0.09)))
_add("playful", "silly", left=dict(w=33, h=34), right=SMILE, y=-10, mouth_w=13, mouth_c=4, mouth_open=4,
     motion=bouncy(0.5, 7), props=("tongue",),
     beats=(_beat(right=dict(bot=-0.5, bot_c=-0.62), left=dict(bot=0.5, bot_c=0.62), tilt=-0.15), SMILE_SHUT))
_add("silly", "silly", left=dict(w=37, h=39), right=dict(w=20, h=21), y=-8, mouth_w=16, mouth_wave=2, mouth_open=6,
     motion=sway(1.1, 7, 0.14), props=("tongue",),
     beats=(_beat(left=dict(w=-17, h=-18), right=dict(w=17, h=18)), dict(spiral=1), dict(cross=1)))
_add("mischief", "silly", PURPLE, eyes=dict(h=26, top=0.36, top_s=0.36, bot=0.16), y=-4, mouth_w=17, mouth_c=7,
     mouth_x=5, motion=sway(1.6, 4, 0.05), beats=(dict(x=18), dict(x=-18), dict(zoom=0.16), dict(mouth_open=6)))
_add("smug", "calm", eyes=dict(h=26, top=0.42, bot=0.16), right=dict(top=0.22, dy=-3), y=-6, mouth_w=14, mouth_c=5,
     mouth_x=10, motion=nodding(2.6, 3), beats=(_beat(eyes=dict(h=-19)), dict(tilt=-0.13), dict(mouth_c=4, mouth_w=5)))
_add("cool", "calm", eyes=dict(w=20, h=8), y=-12, tilt=-0.05, mouth_w=13, mouth_c=5, mouth_x=6, blink=0,
     motion=nodding(1.1, 4), props=("glasses",), beats=(dict(tilt=0.18), dict(mouth_x=-14, tilt=0.1), dict(mouth_open=5)))
_add("whistle", "calm", eyes=dict(h=27, top=0.22), y=-6, x=8, mouth_w=4, mouth_open=6, mouth_x=8,
     motion=sway(1.7, 6, 0.09), props=("notes",), beats=(SMILE_SHUT, dict(x=-20, mouth_x=-16), dict(mouth_open=-3)))

# --- Yêu -------------------------------------------------------------------
_add("love", "soft", PINK, eyes=dict(w=36, h=35), heart=1, y=-4, mouth_w=8, mouth_c=5, blink=0, motion=heartbeat,
     props=("hearts",), beats=(MELT, SWELL, dict(mouth_open=7)))
_add("adore", "soft", PINK, eyes=dict(w=42, h=41), heart=1, gap=52, y=-6, mouth_w=13, mouth_c=3, mouth_open=9,
     blink=0, motion=swoon, props=("hearts", "sparkles", "drool"), beats=(MELT, dict(zoom=0.1)))
_add("crush", "soft", ROSE, eyes=dict(w=32, h=34), y=-6, shine=1, mouth_w=6, mouth_wave=1.6, motion=heartbeat,
     props=("blush", "hearts"), beats=(dict(x=18, y=9), dict(heart=1), SMILE_SHUT))
_add("kiss", "soft", ROSE, left=dict(w=30, h=30), right=SMILE, y=-10, mouth_w=4, mouth_c=0, mouth_open=6,
     motion=sway(1.7, 5, 0.09), props=("flying_kiss", "blush"),
     beats=(_beat(left=dict(bot=0.5, bot_c=0.62), zoom=0.13), dict(mouth_w=6, mouth_c=5, mouth_open=-5)))
_add("cuddle", "soft", ROSE, eyes=CLOSED, y=4, tilt=0.12, mouth_w=9, mouth_c=5, blink=0, motion=sway(2.2, 9, 0.1),
     props=("blush", "hearts"), beats=(dict(tilt=-0.24), dict(zoom=0.14), OPEN_UP))
_add("petted", "soft", eyes=CLOSED, y=8, mouth_w=11, mouth_c=6, blink=0, motion=sway(1.85, 9, 0.12),
     props=("stroking_hand", "blush"),
     beats=(dict(y=7, squash=0.09), _beat(left=dict(top=-0.4, top_c=-0.8, h=8)), dict(mouth_open=5)))
_add("flirt", "soft", ROSE, eyes=dict(h=27, top=0.3), y=-6, tilt=0.08, mouth_w=11, mouth_c=5, mouth_x=6,
     motion=sway(2.4, 6, 0.08), props=("rose", "lashes"), beats=(WINK_L, WINK_R, dict(zoom=0.12)))
_add("shy", "soft", eyes=dict(w=23, h=23, bot=0.18, bot_c=0.2), x=-9, y=6, gap=43, mouth_w=7, mouth_wave=1.6,
     mouth_x=-8, motion=sway(2.4, 5, 0.06), props=("blush",),
     beats=(dict(x=18, mouth_x=14), _beat(eyes=dict(h=-19), y=8), _beat(eyes=dict(w=5, h=7), x=9, y=-8)))
_add("miss_you", "sad", ROSE, eyes=dict(h=29, top=0.22, top_s=-0.35), x=8, y=-10, shine=1, mouth_w=8, mouth_c=-2,
     motion=droop(4.2, 4), props=("thought_cloud",), beats=(SMILE_SHUT, dict(x=-14, y=16)))
_add("jealous", "anger", GREEN, eyes=dict(h=27, top=0.36, top_s=0.3), x=16, mouth_w=9, mouth_c=-3, mouth_x=-6,
     motion=simmer, props=("vein",), beats=(dict(x=-30), _beat(eyes=dict(top=0.14)), dict(mouth_wave=2)))
_add("heartbroken", "sad", BLUE, eyes=dict(h=27, top=0.34, top_s=-0.6), y=10, mouth_w=12, mouth_c=-7,
     motion=droop(2.6, 5), props=("broken_heart", "tear_beads"), beats=(_beat(eyes=dict(h=-25)), dict(mouth_open=6, mouth_wave=1)))

# --- Buồn ------------------------------------------------------------------
_add("sad", "sad", BLUE, eyes=dict(w=29, h=27, top=0.3, top_s=-0.55, top_c=-0.1), y=2, mouth_w=10, mouth_c=-5,
     motion=droop(3.6, 4), beats=(dict(x=-14, y=10), dict(mouth_wave=1.4), dict(y=-9, shine=1)))
_add("cry", "sad", BLUE, eyes=dict(w=29, h=25, top=0.36, top_s=-0.62), y=-14, mouth_w=13, mouth_c=-7, mouth_open=6,
     mouth_wave=1, blink=0, motion=chuckle(0.32, 4), props=("tears",),
     beats=(_beat(eyes=dict(h=-22)), dict(mouth_open=7), dict(tilt=0.12), dict(tilt=-0.12)))
_add("sob", "sad", BLUE, eyes=SQUEEZED, cross=1, y=-18, mouth_w=21, mouth_c=-6, mouth_open=17, blink=0,
     motion=chuckle(0.27, 7), props=("tears", "joy"),
     beats=(dict(tilt=0.16), dict(tilt=-0.16), dict(cross=-1, **_beat(eyes=dict(top=0.4, top_s=-0.6))), dict(mouth_open=-9)))
_add("teary", "sad", ICE, eyes=dict(w=34, h=35, top=0.12, top_s=-0.4), y=-8, shine=1, mouth_w=8, mouth_wave=1.8,
     motion=tremble(0.9), props=("tear_beads",), beats=(dict(y=-8), _beat(eyes=dict(h=-30)), dict(x=14, y=8)))
_add("moved", "soft", ROSE, eyes=dict(w=33, h=34, bot=0.12, top_s=-0.2), y=-8, shine=1, mouth_w=11, mouth_c=5,
     mouth_wave=0.9, motion=sway(3, 4), props=("tear_beads", "hearts"), beats=(SMILE_SHUT, dict(mouth_open=5)))
_add("disappointed", "sad", eyes=dict(h=26, top=0.48, top_s=-0.2), y=10, mouth_w=11, mouth_c=-3, motion=droop(4, 4),
     props=("dust",), beats=(dict(x=18, y=6), _beat(eyes=dict(h=-22), y=8), dict(tilt=0.13)))
_add("gloomy", "sad", BLUE, eyes=dict(h=26, top=0.42, top_s=-0.35), y=16, mouth_w=10, mouth_c=-4,
     motion=droop(4.4, 3), props=("rain",), beats=(dict(y=-10), dict(x=-13, y=7)))
_add("lonely", "sad", ICE, eyes=dict(w=24, h=25, top=0.22, top_s=-0.4), gap=38, y=16, mouth_w=6, mouth_c=-3,
     motion=sway(5, 9, 0.04), beats=(dict(x=30), dict(x=-30), dict(y=-14, shine=1), dict(zoom=-0.16)))
_add("hurt", "sad", left=dict(h=27, top=0.3, top_s=-0.5), right=dict(w=26, h=22, bot=0.4, bot_c=0.4), y=0, cross=0,
     mouth_w=12, mouth_wave=2.4, motion=tremble(1.2), props=("bandage", "tear_beads"),
     beats=(dict(cross=1), dict(tilt=-0.15)))
_add("guilty", "sad", eyes=dict(w=25, h=25, top=0.26, top_s=-0.45), gap=42, x=12, y=12, mouth_w=8, mouth_wave=1.4,
     motion=sway(3, 4, 0.04), props=("sweat",), beats=(dict(x=-26), dict(y=-15, x=-10), _beat(eyes=dict(h=-20))))
_add("regret", "sad", eyes=dict(CLOSED, top_c=0.5, rot=-0.2), y=8, mouth_w=11, mouth_c=-5, blink=0,
     motion=droop(3, 5), props=("dots",), beats=(dict(x=14), dict(x=-14), _beat(eyes=dict(top=-0.2, h=8))))
_add("pleading", "sad", ICE, eyes=dict(PUPPY, w=39, h=42, top_s=-0.12), gap=50, y=-2, shine=1, mouth_w=6, mouth_c=-3,
     motion=sway(2.4, 4, 0.06), props=("tear_beads", "blush"), beats=(dict(tilt=0.18), dict(tilt=-0.18), dict(zoom=0.12, y=-6)))

# --- Bực -------------------------------------------------------------------
_add("angry", "anger", ORANGE, eyes=dict(w=31, h=27, top=0.33, top_s=0.6), gap=44, mouth_w=11, mouth_c=-4,
     motion=simmer, props=("vein",), beats=(dict(mouth_open=7, mouth_w=4), _beat(eyes=dict(top=0.14)), dict(x=16), dict(x=-16)))
_add("furious", "anger", RED, eyes=dict(w=33, h=27, top=0.42, top_s=0.78, bot=0.08), y=-2, gap=43, mouth_w=17,
     mouth_c=-5, mouth_open=7, blink=0, motion=tremble(2.4, 4), props=("steam",),
     beats=(dict(zoom=0.2), dict(mouth_open=9), dict(tilt=0.13), dict(tilt=-0.13)))
_add("rage", "anger", RED, eyes=dict(w=36, h=30, top=0.44, top_s=0.9), y=-10, gap=43, mouth_w=24, mouth_c=-5,
     mouth_open=15, blink=0, motion=tremble(3.6, 6), props=("flames", "teeth"),
     beats=(dict(zoom=0.24), dict(mouth_open=-9), dict(x=18), dict(x=-18)))
_add("annoyed", "anger", eyes=dict(h=27, top=0.45, top_s=0.14), right=dict(top=0.3), y=-2, mouth_w=11, mouth_c=-2,
     mouth_x=6, motion=droop(2, 2), props=("vein",), beats=(dict(x=18, y=-10), _beat(eyes=dict(h=-21)), dict(mouth_x=-12)))
_add("grumpy", "anger", eyes=dict(h=26, top=0.48, top_s=0.36), y=8, mouth_w=16, mouth_c=-7, motion=droop(2.4, 3),
     beats=(dict(x=17), dict(x=-17), dict(y=9, squash=0.1), dict(mouth_wave=2)))
_add("pout", "anger", ROSE, eyes=dict(w=28, h=26, top=0.3, top_s=0.3), x=-12, y=2, mouth_w=6, mouth_c=-4, mouth_open=3,
     motion=simmer, props=("blush",), beats=(dict(x=26, tilt=0.08), dict(squash=-0.08, zoom=0.08), _beat(eyes=dict(h=-20))))
_add("scold", "anger", ORANGE, eyes=dict(h=28, top=0.3, top_s=0.56), y=6, gap=44, mouth_w=14, mouth_c=-2, mouth_open=6,
     motion=chuckle(0.24, 4), props=("symbols",), beats=(dict(zoom=0.16), dict(mouth_open=8), dict(mouth_open=-6)))
_add("glare", "anger", RED, eyes=dict(w=33, h=23, top=0.46, top_s=0.24, bot=0.22), y=0, motion=droop(3, 1.6), blink=0,
     beats=(dict(x=24), dict(x=-24), dict(zoom=0.26), _beat(eyes=dict(top=0.12, bot=0.1))))
_add("stubborn", "anger", eyes=dict(CLOSED, top_c=0.35, rot=0.24), x=-8, y=-6, tilt=-0.1, mouth_w=12, mouth_c=-5, blink=0,
     motion=nodding(2.6, 2), beats=(_beat(left=dict(top=-0.25, h=8), tilt=0.05), dict(x=18, tilt=0.2)))
_add("impatient", "anger", eyes=dict(h=27, top=0.32, top_s=0.12), y=6, mouth_w=9, mouth_c=-1, mouth_wave=1,
     motion=nodding(0.42, 3), props=("clock",), beats=(dict(x=20, y=-16), dict(y=-14), dict(mouth_open=4)))
_add("offended", "anger", eyes=dict(w=28, h=27, top=0.38, top_s=-0.1), x=16, y=-12, tilt=0.1, mouth_w=8, mouth_c=-3,
     mouth_x=8, motion=nodding(2.8, 3), beats=(_beat(eyes=dict(h=-22)), dict(x=-32, tilt=-0.2), dict(y=-8)))
_add("disdain", "calm", eyes=dict(h=27, top=0.5, bot=0.06), right=dict(top=0.36, top_s=-0.12, dy=-4), x=14, y=-4,
     mouth_w=11, mouth_c=-1.5, mouth_x=8, motion=sway(4, 3, 0.03),
     beats=(dict(x=-28, mouth_x=-14), _beat(eyes=dict(h=-20)), dict(y=-10)))

# --- Sợ và bất ngờ ---------------------------------------------------------
_add("surprised", "fear", eyes=dict(w=32, h=39), gap=50, y=-10, mouth_w=5, mouth_open=13, motion=sway(1.8, 3, 0.03),
     props=("exclaim",), beats=(SWELL, _beat(eyes=dict(w=-8, h=-10)), dict(mouth_open=-7)))
_add("startled", "fear", eyes=dict(w=36, h=42), gap=52, y=-16, mouth_w=8, mouth_open=9, motion=tremble(1.8, 3),
     props=("exclaim", "speed_lines"), blink=0, beats=(_beat(eyes=dict(w=-20, h=-22)), dict(zoom=-0.16)))
_add("shocked", "fear", YELLOW, eyes=dict(w=38, h=43), gap=52, y=-4, mouth_w=13, mouth_c=-4, mouth_open=19, blink=0,
     motion=tremble(2.2), props=("lightning",), beats=(_beat(eyes=dict(w=-24, h=-28)), SWELL))
_add("mind_blown", "silly", eyes=dict(w=35, h=38), y=14, gap=50, spiral=0, mouth_w=11, mouth_open=13, blink=0,
     motion=tremble(1.6, 3), props=("explosion",), beats=(dict(spiral=1), dict(star=1), _beat(eyes=dict(w=-20, h=-22))))
_add("scare", "fear", eyes=dict(w=17, h=20), gap=40, y=-6, mouth_w=14, mouth_wave=3, blink=0, motion=tremble(3.2),
     props=("sweat",), beats=(_beat(eyes=dict(w=17, h=20)), dict(x=22), dict(x=-22), _beat(eyes=dict(h=-16))))
_add("nervous", "fear", eyes=dict(w=26, h=27, top=0.12, top_s=-0.25), y=-4, mouth_w=13, mouth_wave=2.4,
     motion=tremble(1.1, 3), props=("sweat",), beats=(dict(x=20), dict(x=-20), _beat(eyes=dict(h=-23)), dict(mouth_open=5)))
_add("panic", "fear", eyes=dict(w=30, h=34), y=-6, mouth_w=18, mouth_open=14, mouth_wave=2, blink=0,
     motion=scanning(0.6, 17), props=("sweat", "speed_lines"), beats=(dict(spiral=1), _beat(eyes=dict(w=-15, h=-17)), dict(cross=1)))
_add("horrified", "fear", ICE, eyes=dict(w=15, h=17), gap=44, y=-10, mouth_w=16, mouth_c=-5, mouth_open=22, mouth_wave=1,
     blink=0, motion=tremble(2.6), props=("sweat",), beats=(_beat(eyes=dict(w=20, h=25)), dict(zoom=-0.14)))
_add("spooked", "fear", ICE, eyes=dict(w=24, h=28), gap=42, x=-12, y=2, mouth_w=12, mouth_wave=2.8, motion=tremble(2.4),
     props=("ghost",), beats=(dict(x=24, y=-10), _beat(eyes=dict(h=-24)), dict(mouth_open=11)))
_add("embarrassed", "soft", ROSE, eyes=SQUEEZED, cross=1, y=4, mouth_w=11, mouth_wave=2.2, blink=0, motion=tremble(1, 4),
     props=("blush", "steam"), beats=(dict(cross=-1), dict(x=16, y=8), dict(x=-16, y=8)))
_add("awkward", "fear", eyes=dict(w=25, h=26), left=dict(h=24), x=14, y=-6, mouth_w=16, mouth_c=2, mouth_wave=1.2,
     motion=sway(3, 4, 0.05), props=("sweat", "dots"), beats=(dict(x=-30), SMILE_SHUT, dict(mouth_w=-8)))
_add("suspicious", "think", eyes=dict(w=32, h=24, top=0.36, bot=0.3), right=dict(top=0.24, dy=-4), mouth_w=9, mouth_c=-2,
     mouth_x=-6, motion=scanning(3.2, 17), beats=(dict(zoom=0.24), _beat(eyes=dict(top=0.1, bot=0.06)), dict(tilt=0.17)))

# --- Suy nghĩ --------------------------------------------------------------
_add("thinking", "think", eyes=dict(w=27, h=26, bot=0.12), right=dict(top=0.2), x=12, y=-18, mouth_w=7, mouth_c=-1,
     mouth_x=14, motion=sway(3.2, 5, 0.05), props=("dots",),
     beats=(dict(x=-24, mouth_x=-26, tilt=-0.1), _beat(eyes=dict(h=-22)), dict(y=18)))
_add("confused", "think", left=dict(w=33, h=35), right=dict(w=26, h=22, top=0.28, dy=5), y=-4, mouth_w=10, mouth_wave=2,
     motion=sway(3, 4, 0.11), props=("question",),
     beats=(_beat(left=dict(w=-7, h=-13, top=0.28, dy=5), right=dict(w=7, h=13, top=-0.28, dy=-5), tilt=-0.2), dict(spiral=0.8)))
_add("doubt", "think", left=dict(h=25, top=0.42), right=dict(w=32, h=34, dy=-7), y=0, mouth_w=11, mouth_c=-2, mouth_x=6,
     motion=droop(3, 2), props=("question",),
     beats=(_beat(left=dict(top=-0.42, h=9, dy=-7), right=dict(top=0.42, h=-9, dy=7), tilt=-0.12), dict(zoom=0.17)))
_add("idea", "joy", eyes=dict(w=33, h=36), y=8, shine=1, mouth_w=12, mouth_c=5, mouth_open=7, motion=bouncy(0.7, 6),
     props=("bulb",), beats=(SMILE_SHUT, dict(y=-9), WINK_R))
_add("enlightened", "soft", YELLOW, eyes=CLOSED, y=4, mouth_w=10, mouth_c=4, blink=0, motion=floating,
     props=("halo", "rays"), beats=(_beat(eyes=dict(top=-0.45, top_c=-0.85, h=14)),))
_add("focused", "think", ICE, eyes=dict(w=31, h=24, top=0.3, top_s=0.18, bot=0.2), y=2, mouth_w=7, mouth_c=-1,
     motion=droop(3, 1.6), beats=(dict(zoom=0.22), _beat(left=dict(h=-21), zoom=0.1), dict(x=12), dict(x=-12)))
_add("searching", "think", left=dict(w=24, h=25, top=0.2), right=dict(w=36, h=37), y=-6, mouth_w=7, mouth_c=1,
     motion=scanning(2.8, 17), props=("magnifier",), beats=(dict(y=14), dict(zoom=0.12), dict(y=-10)))
_add("loading", "think", BLUE, eyes=dict(w=27, h=27, p=3.2), y=8, mouth_w=6, motion=droop(2, 2), props=("spinner",),
     beats=(_beat(eyes=dict(h=-22)), dict(y=-9), dict(spiral=1)))
_add("calculating", "think", ICE, eyes=dict(w=29, h=25, top=0.18, bot=0.14), y=8, mouth_w=8, mouth_wave=1,
     motion=scanning(0.9, 10), props=("numbers",), beats=(dict(y=-13), _beat(eyes=dict(h=-20)), dict(mouth_open=4)))
_add("reading", "think", eyes=dict(w=24, h=23, top=0.24), y=-14, mouth_w=7, mouth_c=2, motion=reading_lines,
     props=("round_glasses", "book"), beats=(dict(mouth_c=4), _beat(eyes=dict(top=-0.24, h=6)), dict(tilt=0.1)))
_add("daydream", "soft", eyes=dict(h=28, top=0.2, top_c=0.1), x=8, y=-10, shine=1, mouth_w=9, mouth_c=4,
     motion=swoon, props=("thought_cloud",), beats=(SMILE_SHUT, dict(y=-7), dict(tilt=0.13)))
_add("remembering", "think", eyes=dict(w=28, h=28, bot=0.1), x=-14, y=-18, mouth_w=7, mouth_x=-8, motion=sway(4, 5, 0.06),
     props=("dots",), beats=(_beat(eyes=dict(h=-25)), dict(x=28, mouth_x=16), dict(mouth_c=4)))

# --- Cơ thể ----------------------------------------------------------------
_add("sleepy", "sleepy", eyes=dict(h=24, top=0.42, top_c=0.12), y=2, mouth_w=5, mouth_open=3, blink=0, motion=doze,
     beats=(dict(tilt=0.17), dict(tilt=-0.17), dict(mouth_open=5)))
_add("yawn", "sleepy", eyes=dict(h=25, top=0.36, top_c=0.1), y=-6, mouth_w=11, mouth_open=2, blink=0, motion=yawning,
     props=("tear_beads",), beats=(dict(tilt=0.1),))
_add("sleep", "sleepy", eyes=CLOSED, y=8, mouth_w=4, mouth_open=3, blink=0, motion=slumber, props=("zzz", "nightcap"),
     beats=(dict(tilt=0.15, x=7), dict(tilt=-0.15, x=-7), dict(mouth_c=4, mouth_w=5)))
_add("tired", "sleepy", eyes=dict(h=25, top=0.5, top_s=-0.2, bot=0.08), y=8, mouth_w=10, mouth_open=3, mouth_c=-2,
     motion=droop(2.4, 6), props=("sweat", "dust"), beats=(dict(tilt=0.2), _beat(eyes=dict(h=-21)), dict(squash=0.13, y=9)))
_add("hungry", "sad", eyes=dict(w=32, h=34), x=8, y=4, shine=1, mouth_w=9, mouth_wave=1.6, motion=sway(2.6, 4),
     props=("food_dream", "drool"), beats=(dict(x=-16, y=18), SMILE_SHUT, dict(mouth_open=8)))
_add("drooling", "silly", eyes=dict(w=35, h=37), y=-8, star=0.0, shine=1, mouth_w=14, mouth_c=4, mouth_open=8,
     motion=swoon, props=("drool", "sparkles"), beats=(dict(heart=1, shine=-1, g=-163, b=-117), SMILE_SHUT, dict(zoom=0.15)))
_add("eating", "joy", eyes=dict(w=28, h=28), y=-22, mouth_w=11, mouth_open=3, motion=chewing, props=("cookie",),
     beats=(SMILE_SHUT, dict(x=9), dict(x=-9), dict(y=8)))
_add("full", "sleepy", eyes=CLOSED, y=-2, squash=0.1, mouth_w=13, mouth_c=6, blink=0, motion=sway(3.6, 6, 0.07),
     props=("blush",), beats=(dict(mouth_open=9), dict(zoom=0.1), _beat(eyes=dict(top=-0.25, top_c=-0.6, h=5))))
_add("thirsty", "sad", eyes=dict(h=25, top=0.36, top_s=-0.2), y=2, mouth_w=12, mouth_open=7, motion=droop(1.2, 3),
     props=("tongue", "sun"), beats=(dict(tilt=0.15), _beat(eyes=dict(h=-20)), dict(y=9)))
_add("drinking", "joy", eyes=dict(w=27, h=27), y=-22, mouth_w=4, mouth_open=4, motion=chewing, props=("drink",),
     beats=(SMILE_SHUT, _beat(eyes=dict(h=-23)), dict(shine=1)))
_add("cold", "fear", ICE, eyes=dict(w=25, h=24, bot=0.14, top=0.1), gap=41, y=4, mouth_w=14, mouth_wave=2.8, blink=1,
     motion=tremble(2.8), props=("snow",), beats=(dict(cross=1), dict(squash=0.1, y=8), _beat(eyes=dict(h=-20))))
_add("hot", "sad", ORANGE, eyes=dict(h=25, top=0.4, top_s=-0.2), y=6, mouth_w=13, mouth_open=8, motion=droop(1.3, 4),
     props=("sun_and_fan", "sweat", "tongue"), beats=(dict(tilt=0.16), dict(tilt=-0.16), _beat(eyes=dict(h=-21))))
_add("sick", "sleepy", GREEN, eyes=dict(w=28, h=24, top=0.42, top_s=-0.28, bot=0.08), mouth_w=14, mouth_wave=2.6,
     motion=whirl, props=("sweat",), beats=(dict(spiral=0.9), _beat(eyes=dict(h=-20))))
_add("fever", "sleepy", (255, 164, 150), eyes=dict(h=25, top=0.44, top_s=-0.3), y=-2, mouth_w=9, mouth_wave=1.4,
     motion=droop(2.8, 5), props=("thermometer", "steam", "blush"), beats=(_beat(eyes=dict(h=-21)), dict(tilt=0.17)))
_add("masked", "calm", eyes=dict(h=27, top=0.2, top_s=-0.15), y=-20, mouth_w=8, props=("mask",),
     beats=(SMILE_SHUT, _beat(eyes=dict(h=-23)), dict(x=16)))
_add("sneeze", "calm", eyes=dict(h=27, top=0.16), y=-6, mouth_w=11, mouth_open=2, blink=0, motion=sneezing,
     props=("sneeze_spray",))
_add("hiccup", "calm", eyes=dict(w=31, h=33), y=-4, mouth_w=6, mouth_open=2, motion=hiccuping,
     beats=(dict(x=14), dict(x=-14), _beat(eyes=dict(top=0.3))))
_add("nauseous", "sleepy", GREEN, eyes=dict(w=27, h=25, bot=0.12, top=0.14), y=-4, mouth_w=16, mouth_wave=3.4,
     motion=whirl, props=("green_goo",), beats=(dict(cross=1), dict(mouth_open=8), dict(spiral=1)))
_add("dizzy", "silly", eyes=dict(w=31, h=31), spiral=1, y=-2, mouth_w=13, mouth_wave=3.4, blink=0, motion=whirl,
     props=("orbit",), beats=(dict(tilt=0.2), dict(tilt=-0.2), dict(mouth_open=8)))
_add("hypnotized", "silly", PURPLE, eyes=dict(w=36, h=36), spiral=1, gap=50, y=-6, mouth_w=9, mouth_open=5, blink=0,
     motion=sway(2.2, 11, 0.1), beats=(SWELL, dict(mouth_wave=2.4), dict(zoom=-0.1)))
_add("fainted", "sleepy", eyes=dict(w=24, h=24), ex=1, y=10, tilt=0.14, mouth_w=13, mouth_wave=2, blink=0,
     motion=droop(3, 4), props=("orbit", "tongue"), beats=(dict(tilt=-0.28), dict(ex=-1, spiral=1)))
_add("low_battery", "sleepy", (190, 196, 210), eyes=dict(h=24, top=0.5), y=14, mouth_w=9, mouth_c=-3, blink=0, motion=doze,
     props=("low_power",),
     beats=(dict(tilt=0.2, y=6), _beat(eyes=dict(top=-0.3, h=5)), _beat(eyes=dict(h=-18), mouth_open=6)))
_add("charging", "soft", LIME, eyes=CLOSED, y=14, mouth_w=10, mouth_c=5, blink=0, motion=slumber, props=("charge",),
     beats=(_beat(eyes=dict(top=-0.42, top_c=-0.8, h=9)), SWELL))

# --- Hóa thân --------------------------------------------------------------
_add("cat", "calm", left=dict(h=33), right=dict(h=33), y=-2, mouth_w=10, mouth_c=4, motion=sway(3, 5, 0.06), props=("cat",),
     beats=(SMILE_SHUT, _beat(eyes=dict(w=-14, h=3)), dict(tilt=0.2), dict(mouth_open=6)))
_add("dog", "joy", eyes=dict(w=30, h=32), y=-10, mouth_w=13, mouth_c=5, mouth_open=6, motion=chuckle(0.24, 4),
     props=("dog", "tongue"), beats=(SMILE_SHUT, dict(tilt=0.26), dict(tilt=-0.26), dict(shine=1)))
_add("bunny", "joy", ROSE, eyes=dict(w=27, h=32), y=2, mouth_w=7, mouth_c=2, motion=bouncy(0.7, 8),
     props=("bunny", "bunny_teeth"), beats=(SMILE_SHUT, dict(shine=1), dict(tilt=0.14)))
_add("bear", "soft", eyes=dict(w=24, h=26), gap=44, y=-4, mouth_w=9, mouth_c=5, motion=sway(3, 6, 0.08), props=("bear",),
     beats=(SMILE_SHUT, dict(mouth_open=8), dict(shine=1)))
_add("frog", "silly", eyes=dict(w=30, h=30), gap=54, y=-22, mouth_w=40, mouth_c=9, motion=bouncy(1.0, 9),
     props=("frog",), beats=(_beat(left=dict(h=-26)), _beat(right=dict(h=-26)), dict(zoom=0.09), dict(mouth_open=5)))
_add("chick", "joy", YELLOW, eyes=dict(w=21, h=24), gap=40, y=-6, motion=nodding(0.5, 4), props=("chick",),
     beats=(SMILE_SHUT, dict(tilt=0.24), dict(tilt=-0.24), dict(y=12)))
_add("king", "calm", YELLOW, eyes=dict(h=28, top=0.32), y=10, mouth_w=13, mouth_c=4, motion=nodding(3, 3), props=("crown",),
     beats=(SMILE_SHUT, dict(tilt=-0.13), _beat(eyes=dict(top=-0.3))))
_add("angel", "soft", ICE, eyes=dict(w=30, h=32), y=-4, shine=1, mouth_w=9, mouth_c=5, motion=floating, props=("halo", "wings"),
     beats=(SMILE_SHUT, dict(tilt=0.13)))
_add("devil", "silly", RED, eyes=dict(h=28, top=0.32, top_s=0.5), y=-2, mouth_w=18, mouth_c=6, motion=sway(1.5, 5, 0.08),
     props=("horns", "devil_tail", "fangs"), beats=(dict(mouth_open=7), dict(zoom=0.16), _beat(left=dict(h=-25), tilt=-0.1)))
_add("wizard", "think", PURPLE, eyes=dict(w=29, h=30, top=0.12), y=8, shine=1, mouth_w=10, mouth_c=4, motion=floating,
     props=("wizard_hat", "sparkles"), beats=(dict(star=1), WINK_R, _beat(eyes=dict(h=-26))))
_add("pirate", "silly", left=dict(w=32, h=31, top=0.16, top_s=0.2), right=dict(w=26, h=24), y=10, mouth_w=17, mouth_c=5,
     mouth_x=4, motion=sway(2.6, 8, 0.12), props=("pirate_hat", "eye_patch"),
     beats=(dict(mouth_open=9), _beat(left=dict(top=0.24, bot=0.16)), dict(zoom=0.12)))
_add("ninja", "think", eyes=dict(w=31, h=22, top=0.26, top_s=0.36, bot=0.1), y=0, motion=droop(2.6, 2), props=("ninja_band",),
     beats=(dict(x=28), dict(x=-28), dict(zoom=0.2), dict(y=16)))
_add("detective", "think", left=dict(w=26, h=22, top=0.34), right=dict(w=36, h=36), y=-6, motion=scanning(3.4, 11), mouth_w=6,
     props=("magnifier", "mustache"), beats=(dict(zoom=0.14), dict(y=12), dict(tilt=0.14)))
_add("gentleman", "calm", left=dict(h=27, top=0.28), right=dict(w=30, h=30), y=8, motion=nodding(3, 3), mouth_w=6, mouth_c=2,
     props=("top_hat", "monocle", "mustache"), beats=(SMILE_SHUT, dict(y=9, tilt=0.08), dict(tilt=-0.13)))
_add("chef", "joy", eyes=SMILE, y=8, mouth_w=13, mouth_c=6, blink=0, motion=bouncy(0.8, 5), props=("chef_hat", "blush"),
     beats=(OPEN_UP, WINK_L, dict(mouth_open=6)))
_add("graduate", "joy", eyes=dict(w=31, h=33), y=10, shine=1, mouth_w=14, mouth_c=5, mouth_open=5, motion=bouncy(0.8, 6),
     props=("grad_cap", "confetti"), beats=(SMILE_SHUT, dict(tilt=0.12)))
_add("santa", "joy", eyes=SMILE, y=6, mouth_w=13, mouth_c=5, mouth_open=7, blink=0, motion=chuckle(0.34, 5),
     props=("santa_hat", "snow", "blush"), beats=(OPEN_UP, WINK_R))
_add("vampire", "silly", (255, 120, 130), eyes=dict(h=27, top=0.34, top_s=0.3), y=-4, mouth_w=16, mouth_c=5,
     motion=sway(2.6, 7, 0.06), props=("fangs",), beats=(dict(mouth_open=11, zoom=0.14), dict(x=20), dict(x=-20)))
_add("cute", "soft", ROSE, eyes=dict(w=32, h=34), y=-2, shine=1, mouth_w=7, mouth_c=5, motion=sway(1.9, 6, 0.12),
     props=("bow", "lashes", "blush"), beats=(SMILE_SHUT, WINK_L, WINK_R, dict(zoom=0.1)))
_add("nerd", "think", eyes=dict(w=27, h=28), y=-6, mouth_w=10, mouth_c=3, mouth_open=4, motion=nodding(1.8, 3),
     props=("round_glasses", "bunny_teeth"), beats=(dict(shine=1, zoom=0.1), dict(y=-9), _beat(eyes=dict(top=0.3))))
_add("alien", "silly", LIME, eyes=dict(w=25, h=39, rot=-0.42), gap=41, y=4, mouth_w=5, mouth_open=3, motion=floating,
     props=("antennas",), beats=(_beat(eyes=dict(h=-33)), dict(zoom=0.17), dict(mouth_w=6, mouth_wave=2)))

# --- Hoạt động -------------------------------------------------------------
_add("music", "joy", eyes=SMILE, y=-4, mouth_w=9, mouth_c=5, blink=0, motion=dance(1.2), props=("notes",),
     beats=(OPEN_UP, dict(mouth_open=7), WINK_L))
_add("dj", "silly", PURPLE, eyes=dict(h=26, top=0.36), y=0, mouth_w=12, mouth_c=4, mouth_x=5, motion=nodding(0.52, 7),
     props=("headphones", "notes"), beats=(SMILE_SHUT, dict(tilt=0.2), dict(tilt=-0.2)))
_add("singing", "joy", eyes=CLOSED, y=-14, mouth_w=11, mouth_open=6, blink=0, motion=singing_out,
     props=("microphone", "notes"), beats=(_beat(eyes=dict(top=-0.45, top_c=-0.85, h=11)), dict(tilt=0.17), dict(y=-9)))
_add("gaming", "think", ICE, eyes=dict(w=31, h=29, top=0.14), y=-18, mouth_w=8, mouth_wave=1, motion=scanning(0.8, 7),
     props=("gamepad",), beats=(dict(tilt=0.22), dict(tilt=-0.22), _beat(eyes=dict(h=5, top=-0.14), mouth_open=7), SMILE_SHUT))
_add("workout", "anger", eyes=dict(h=27, top=0.24, top_s=0.36, bot=0.12), y=-18, mouth_w=14, mouth_open=6, motion=lifting,
     props=("dumbbell", "sweat", "teeth"), beats=(dict(cross=1), SMILE_SHUT))
_add("selfie", "joy", left=dict(w=31, h=32), right=SMILE, y=-20, tilt=0.12, mouth_w=13, mouth_c=6, motion=sway(1.9, 4, 0.05),
     props=("camera_flash",), beats=(_beat(right=dict(bot=-0.5, bot_c=-0.62), left=dict(bot=0.5, bot_c=0.62), tilt=-0.24), SMILE_SHUT))
_add("football", "joy", eyes=dict(w=30, h=32), y=-4, mouth_w=11, mouth_c=5, mouth_open=4, motion=following_ball, props=("ball",),
     beats=(SMILE_SHUT, dict(mouth_open=6)))
_add("rich", "joy", YELLOW, eyes=dict(w=34, h=35), y=-4, star=1, mouth_w=16, mouth_c=6, mouth_open=5, blink=0,
     motion=bouncy(0.6, 7), props=("money",), beats=(dict(star=-1, **_beat(eyes=dict(bot=0.5, bot_c=0.62))), SWELL))
_add("hacker", "think", LIME, eyes=dict(w=31, h=23, top=0.28, top_s=0.1), y=0, mouth_w=11, mouth_c=3, mouth_x=6,
     motion=scanning(1.3, 9), props=("code_rain",), beats=(dict(zoom=0.17), _beat(eyes=dict(top=0.16))))
_add("glitch", "silly", ICE, eyes=dict(w=29, h=28, p=4), y=-2, mouth_w=12, mouth_wave=2.6, motion=glitching,
     props=("static_noise",), beats=(dict(ex=1), dict(spiral=1), dict(r=0, g=-40), _beat(left=dict(h=-24))))
_add("rainy", "calm", ICE, eyes=dict(w=28, h=29), y=6, mouth_w=8, mouth_c=2, motion=sway(3, 5, 0.05), props=("umbrella", "drizzle"),
     beats=(dict(y=-13, x=9), SMILE_SHUT, dict(x=-16)))
_add("spring", "soft", ROSE, eyes=dict(w=30, h=31), y=-6, mouth_w=9, mouth_c=5, motion=sway(3.2, 6, 0.09), props=("petals", "blush"),
     beats=(SMILE_SHUT, dict(y=-9, shine=1), dict(tilt=0.14)))
_add("butterfly", "calm", eyes=dict(w=32, h=34), y=6, shine=1, mouth_w=7, mouth_c=4, mouth_open=2, motion=following_butterfly,
     props=("butterfly_visitor",), beats=(SMILE_SHUT, dict(mouth_open=5)))
_add("balloon", "joy", eyes=dict(w=31, h=33), y=-6, mouth_w=11, mouth_c=5, mouth_open=4, motion=floating, props=("balloons",),
     beats=(SMILE_SHUT, dict(y=-11, x=13), dict(y=-11, x=-13)))
_add("bubbles", "calm", ICE, eyes=dict(w=30, h=31), y=-6, mouth_w=4, mouth_open=6, motion=sway(2.8, 4, 0.05),
     props=("soap_bubbles",), beats=(_beat(eyes=dict(h=-26), mouth_open=3), dict(y=-10, x=14), SMILE_SHUT))
_add("stargazing", "soft", ICE, eyes=dict(w=33, h=34), y=4, shine=1, mouth_w=7, mouth_c=4, motion=floating, props=("night",),
     beats=(dict(x=-14, y=-7), dict(x=14, y=-7), SMILE_SHUT))
