"""Mỗi cảm xúc kêu thế nào.

Một câu kêu là chuỗi các mẩu: Say (giọng Fia), Fx (tiếng động) và Rest (nghỉ).
VOICES có vài câu cho mỗi cảm xúc; mỗi lần kêu chọn một câu rồi đổi nhẹ cao độ
và nhịp, nên không có hai lần giống hệt nhau.
CUES là tiếng động khớp với chuyển động lặp lại trên mặt: nhai, hắt xì, bóng nảy.
"""
from dataclasses import dataclass, field

import numpy as np

from fia.services import synth


@dataclass(frozen=True)
class Say:
    notes: tuple
    seconds: float
    vowels: str = "u"
    level: float = 0.8
    options: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Fx:
    name: str
    options: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Rest:
    seconds: float


@dataclass(frozen=True)
class Cue:
    """Phát mỗi period giây theo đồng hồ của khuôn mặt, lệch offset giây."""
    period: float
    offset: float
    phrase: tuple


def _s(notes, seconds, vowels="u", level=0.8, **options):
    """Viết gọn: "0 5 3" là lướt qua ba nốt."""
    return Say(tuple(float(n) for n in str(notes).split()), seconds, vowels, level, options)


def _fx(name, **options):
    return Fx(name, options)


def _laugh(start, count, vowel="a", step=-1.0, seconds=0.11, gap=0.05, level=0.8):
    phrase = []
    for i in range(count):
        note = start + step * i
        phrase += [_s(f"{note + 2} {note - 1}", seconds, vowel, level, breath=0.18), Rest(gap)]
    return tuple(phrase)


def _sing(notes, seconds=0.2, vowels="u", level=0.75):
    return tuple(_s(n, seconds, vowels, level, release=0.05) for n in notes)


R = Rest
HUH, UHOH = _s("0 2 9", .28, "ua"), (_s("7 6", .13, "a"), R(.07), _s("2 0", .24, "o"))

VOICES = {
    # Bình thường
    "idle": ((_s("5 7", .1, "u", .45),), (_s("4 8 5", .2, "mu", .4),), (_s("7 5", .09, "i", .4), R(.06), _s("9", .08, "i", .4))),
    "curious": ((_s("2 3 10", .34, "u"),), (_s("4", .09, "o"), R(.07), _s("5 12", .24, "ui"))),
    "bored": ((_s("3 1 -4", .85, "ua", .6, breath=.2),), (_s("0 -1 -3", .7, "m", .6),)),
    "content": ((_s("2 5 3", .5, "m", .6),), (_s("5 4", .3, "m", .55), R(.05), _s("7 5", .35, "mu", .55))),
    "relieved": ((_fx("puff", seconds=.7, low=300, high=1600), _s("5 -2", .5, "a", .5, breath=.4)), (_s("7 3 -1", .7, "ua", .6, breath=.35),)),
    "meditate": ((_s("-7", 1.9, "oom", .6, vibrato=.12, attack=.3, release=.7),), (_fx("bell", note=0, seconds=2.2, level=.5),)),
    # Vui
    "happy": ((_s("5 9", .12, "a"), R(.04), _s("9 14 12", .24, "i")), (_s("7 12 10", .28, "ui"),), _sing((5, 9, 12), .1, "a")),
    "giggle": (_laugh(12, 5, "i", -.6, .07, .04, .6), _laugh(14, 4, "e", -1, .08, .05, .6)),
    "laugh": (_laugh(10, 7, "a", -1, .11, .05), (*_laugh(8, 4, "a", .5), *_laugh(12, 5, "a", -1.5))),
    "grin": ((_s("7 11", .3, "ei"),), _laugh(5, 3, "e", 1, .09, .05)),
    "beam": ((_s("5 12", .4, "a"), _fx("chime", notes=(17, 21, 24))), (_s("7 14 12", .5, "ai"),)),
    "excited": ((_s("7 14", .11, "i"), R(.03), _s("9 16", .11, "i"), R(.03), _s("12 19 17", .3, "ia")), (*_sing((7, 12, 7, 12), .08, "i"), _s("14 19", .25, "a"))),
    "hyper": (_sing((12, 9, 14, 10, 16, 12, 17), .06, "i"), (_s("5 17 7 19 9", .5, "ia"),)),
    "cheer": ((_s("3 12 11", .55, "ea"),), (_s("5 8", .14, "i"), R(.05), _s("5 8", .14, "i"), R(.05), _s("7 15 12", .45, "ea"))),
    "celebrate": ((_fx("slide", start=5, end=29, seconds=.5, level=.25), _fx("thunder", seconds=.7, level=.5), _s("7 14 12", .4, "ua")), (_s("5 14", .4, "ua"), _fx("crunch", grains=14, seconds=.5, level=.3))),
    "party": ((*_sing((5, 5, 12), .12, "a"), _s("14 12", .3, "ea")), (_fx("slide", start=0, end=14, seconds=.3, level=.35), _fx("slide", start=14, end=0, seconds=.25, level=.35), _s("9 14", .25, "i"))),
    "birthday": ((_s("0", .14, "a"), R(.03), _s("0", .1, "a"), *_sing((2, 0, 5), .24, "a"), _s("4", .45, "a")), (_fx("puff", seconds=.55, low=600, high=3500, attack=.15), _s("7 14", .3, "ea"))),
    "victory": ((*_sing((5, 5, 5), .09, "a"), _s("5", .25, "a"), _s("1", .2, "a"), _s("3", .2, "a"), _s("5 5", .5, "a")), _sing((0, 4, 7, 12), .13, "a")),
    "proud": ((_s("0 2", .18, "m"), R(.04), _s("7 9 7", .45, "ma")), (_fx("chime", notes=(12, 16, 19), gap=.06, level=.4), _s("4 7", .35, "m"))),
    "hopeful": ((_s("2 4 9", .55, "ua", .65, breath=.15),), _sing((4, 7, 11), .18, "u", .6)),
    "grateful": ((_s("4 9 7", .35, "ma"), R(.05), _s("5 2", .3, "a", .65)), (_s("7 5 9 5", .6, "mua", .7),)),
    "awe": ((_s("2 7 5", .9, "uoa", .7, breath=.15),), (_s("0 9", .6, "ua", .7), _fx("chime", notes=(24, 28, 31), level=.3))),
    # Tinh nghịch
    "wink": ((_fx("pop", pitch=1100), _s("7 12", .14, "i")), (_s("9 7 14", .2, "ei"),)),
    "playful": ((_s("5 4 5 4 5", .55, "e", .7, rough=.35, breath=.2),), (_s("10 7", .1, "e"), R(.04), _s("10 7", .1, "e"), R(.04), _s("12 5", .2, "ea"))),
    "silly": ((_s("0 12 -2 14 0", .8, "uau"),), (_s("3 10", .13, "o"), _fx("slide", start=12, end=-6, seconds=.35), _s("2 -3", .2, "e"))),
    "mischief": (_laugh(0, 4, "e", .7, .1, .07, .7), (_s("-3 2 0", .5, "me", .7),)),
    "smug": ((_s("0 4 2", .45, "m", .7),), (_s("2", .1, "e"), R(.05), _s("4 1", .3, "e"))),
    "cool": ((_s("-5 -3 -8", .5, "ea", .7),), (_fx("tick", pitch=1500), R(.18), _fx("tick", pitch=1500), R(.12), _s("-3 0", .25, "e", .7))),
    "whistle": ((_fx("whistle", notes=(19, 24, 21, 26, 24), seconds=1.1),), (_fx("whistle", notes=(24, 24, 19), seconds=.5), _fx("whistle", notes=(21, 28), seconds=.5))),
    # Yêu
    "love": ((_s("5 9 7", .5, "ma", .7, breath=.15),), (_s("4 7", .2, "u", .7), R(.05), _s("9 7 5", .55, "ua", .7, breath=.15))),
    "adore": ((_s("2 12 9", .8, "oa", .75, breath=.15),), (_s("7 14", .3, "ia"), _s("12 9 7", .5, "a", .7, breath=.2))),
    "crush": ((_s("7 9", .1, "i", .6), R(.08), _s("9 7 8", .35, "ui", .6, vibrato=.6, speed=9)), (_s("5 10 8", .5, "mu", .6, breath=.2),)),
    "kiss": ((_s("12 17", .09, "u", .6), _fx("pop", pitch=900, level=.6), R(.1), _s("9 7", .25, "a", .6, breath=.25)), (_fx("pop", pitch=1000), R(.12), _fx("pop", pitch=1250))),
    "cuddle": ((_s("3 5 2", .7, "m", .6),), (_s("5 7 4", .5, "mu", .6, breath=.15),)),
    "petted": ((_s("4 6 3", .45, "mu", .55),), (_s("6 9 5", .4, "ma", .55, breath=.12),), (_s("2 4", .5, "m", .5),)),
    "flirt": ((_s("2 9 4", .55, "ea", .7),), (_fx("whistle", notes=(12, 26), seconds=.35), _fx("whistle", notes=(26, 12), seconds=.5))),
    "shy": ((_s("9 7", .12, "u", .45), R(.12), _s("7 8 5", .3, "mu", .4)), (_s("10 11 9", .4, "i", .38, vibrato=.7),)),
    "miss_you": ((_s("7 5 2", .9, "ua", .6, breath=.2),), (_s("4 5", .3, "m", .55), _s("5 0", .6, "u", .55))),
    "jealous": ((_s("-2 1 -4", .5, "m", .7, rough=.5),), (_s("3 0", .2, "e", .7, rough=.3), R(.06), _s("0 -5", .3, "m", .6))),
    "heartbroken": ((_fx("crunch", grains=5, seconds=.1), _s("7 5 -3", 1., "ua", .7, vibrato=.9, breath=.15)), (_s("5 0", .5, "a", .6, vibrato=1), _s("3 -5", .7, "u", .6, vibrato=1))),
    # Buồn
    "sad": ((_s("5 3 -2", .8, "u", .65, breath=.12),), (_s("3 5", .25, "m", .6), _s("4 -1", .55, "ua", .6))),
    "cry": ((_s("7 9 2", .6, "ua", vibrato=1.1, speed=8), R(.08), _fx("puff", seconds=.18, attack=.1), _s("7 8 0", .7, "ua", vibrato=1.2, speed=8)), (*_laugh(7, 4, "u", -1, .16, .07, .7),)),
    "sob": ((_s("12 14 5", .8, "a", .9, vibrato=1.5, speed=8, breath=.1), _fx("puff", seconds=.25, attack=.15), _s("10 12 2", .9, "a", .9, vibrato=1.5, speed=7)), (*_laugh(12, 3, "a", -1, .2, .05), _s("11 1", .7, "ua", vibrato=1.4))),
    "teary": ((_s("7 6 8 6", .6, "m", .5, vibrato=1.2, speed=9),), (_fx("puff", seconds=.15, attack=.1, high=4000), R(.08), _fx("puff", seconds=.18, attack=.12, high=4000), _s("6 3", .35, "u", .5))),
    "moved": ((_s("4 9 7", .7, "oa", .65, vibrato=.9, breath=.15),), (_fx("puff", seconds=.18, attack=.12), _s("7 10 5", .5, "ma", .6, vibrato=.8))),
    "disappointed": ((_s("5 4", .2, "a", .65), _s("2 -5", .7, "ua", .6, breath=.25)), (_fx("slide", start=7, end=-5, seconds=.7, level=.3),)),
    "gloomy": ((_s("-3 -5", 1.1, "u", .6, breath=.2),), (_s("0 -2 -7", .9, "mo", .6),)),
    "lonely": ((_s("7 9 4", 1.2, "u", .5, breath=.15, attack=.15, release=.4),), (_s("5", .2, "u", .45), R(.35), _s("7 2", .5, "u", .4))),
    "hurt": ((_s("14 9", .18, "a", .9), R(.07), _s("7 4", .4, "u", .6, vibrato=.9)), (_s("10 14 7", .3, "ai"), _fx("puff", seconds=.3))),
    "guilty": ((_s("3 2", .15, "u", .5), R(.12), _s("2 3 0", .4, "me", .45)), (_s("4 1 2 -1", .6, "m", .5),)),
    "regret": ((_fx("puff", seconds=.4, attack=.25), _s("2 -4", .7, "a", .5, breath=.35)), (_s("0 -3", .3, "o", .55), _s("-2 -7", .6, "o", .5, breath=.2))),
    "pleading": ((_s("7 12 9", .6, "iu", .6, vibrato=.7),), (_s("9 12", .25, "u", .6), R(.06), _s("9 14 10", .6, "ui", .6, vibrato=.8))),
    # Bực
    "angry": ((_s("-4 -1 -6", .5, "a", .85, rough=.8),), (_s("0 2", .13, "e", rough=.6), R(.05), _s("2 -6", .35, "a", .85, rough=.8))),
    "furious": ((_s("-5 4 -3", .8, "a", .95, rough=1),), (_s("3 5", .15, "a", .9, rough=1), R(.04), _s("5 7", .15, "a", .9, rough=1), R(.04), _s("7 -5", .6, "a", .95, rough=1))),
    "rage": ((_s("-7 9 7 -9", 1.2, "oa", 1, rough=1, breath=.15),), (_s("-9 -5 -9", .9, "a", 1, rough=1, breath=.2), _s("5 9 0", .5, "a", 1, rough=1))),
    "annoyed": ((_fx("tick", pitch=1900), _s("2 -2", .35, "a", .65, rough=.3, breath=.2)), (_s("3 1", .15, "e", .7, rough=.3), R(.05), _s("1 -3", .3, "e", .65, rough=.3))),
    "grumpy": ((_s("-5 -4 -7", .6, "m", .8, rough=.6),), (_s("-4 -2", .14, "m", rough=.5), _s("-3 -6", .14, "u", rough=.5), _s("-5 -2 -8", .3, "m", rough=.6))),
    "pout": ((_s("7 2", .2, "m", .75), _fx("puff", seconds=.25, level=.35)), (_s("4 9 3", .35, "mi", .7),)),
    "scold": (tuple(p for n in (5, 3, 7, 4, 8, 2) for p in (_s(f"{n} {n - 2}", .09, "e", .8, rough=.3), R(.03))), tuple(p for n in (4, 7, 5, 9, 0) for p in (_s(f"{n} {n - 4}", .1, "a", .8, rough=.4), R(.03)))),
    "glare": ((_s("-9 -8", 1., "m", .8, rough=1),), (_s("-7 -10", .7, "m", .8, rough=.9),)),
    "stubborn": ((_s("2 4", .12, "m"), R(.05), _s("2 -3", .3, "m")), (_s("5 0", .2, "ma", .75, rough=.2), R(.1), _s("5 0", .2, "ma", .75, rough=.2))),
    "impatient": ((_s("4 2", .1, "e", .7), R(.05), _s("4 2", .1, "e", .7), R(.05), _s("6 9", .25, "e", .7)), (_s("2 1 2 0", .6, "m", .65, rough=.2),)),
    "offended": ((_s("2 11", .22, "e"), _fx("puff", seconds=.2)), (_s("9 12 4", .35, "ma", .75),)),
    "disdain": ((_s("4 0", .25, "e", .55, breath=.35),), (_fx("puff", seconds=.22, low=700, high=3500), _s("0 -3", .2, "m", .55))),
    # Sợ và bất ngờ
    "surprised": ((_s("4 14", .2, "oa", .85),), (_s("7 16 14", .32, "ua", .85),)),
    "startled": ((_s("9 19", .11, "i", .9), _fx("puff", seconds=.2, attack=.12)), (_s("7 17 9", .16, "a", .9),)),
    "shocked": ((_fx("thunder", seconds=.9, level=.7), _s("5 16", .4, "a", .8)), (_s("7 5 17", .6, "oa", .9),)),
    "mind_blown": ((_fx("slide", start=-5, end=26, seconds=.45, level=.3), _fx("thunder", seconds=1., level=.75), _s("9 2", .5, "ua", .7)), (_fx("thunder", seconds=.8), _s("2 14 10", .7, "oa", .75))),
    "scare": ((_s("12 13 11 13", .55, "i", .75, vibrato=1.5, speed=12),), (_s("14 10", .1, "i"), R(.04), _s("15 11", .1, "i"), R(.04), _s("16 12 14", .35, "i", vibrato=1.5, speed=12))),
    "nervous": ((_s("7 8 6", .4, "e", .6, vibrato=1, speed=10),), (_s("5", .07, "e", .6), R(.04), _s("5", .07, "e", .6), R(.04), _s("6 7", .25, "e", .6, vibrato=.9))),
    "panic": (tuple(p for n in (12, 14, 12, 15, 13, 16) for p in (_s(f"{n} {n + 3}", .09, "a", .85), R(.02))), (_s("9 17 10 18 11", .9, "a", .85, vibrato=1),)),
    "horrified": ((_s("7 18 17 16", 1.1, "a", .9, vibrato=1.1, speed=9, breath=.12),), (_fx("puff", seconds=.35, attack=.28), _s("14 17", .7, "ia", .85, vibrato=1.2))),
    "spooked": ((_s("-2 5 -3", 1.1, "u", .5, vibrato=.9, breath=.3), R(.1), _s("14 17", .13, "i", .8)), (_s("12 11 13", .5, "ui", .7, vibrato=1.3, speed=11),)),
    "embarrassed": ((_s("9 12 7", .4, "ia", .65, vibrato=.6), _fx("puff", seconds=.35, low=900, high=5000)), (_s("10 9 11 8", .55, "m", .6, vibrato=.9),)),
    "awkward": ((_s("2", .5, "e", .5), R(.25), *_laugh(4, 2, "e", -2, .1, .1, .5)), (_s("3 2 3", .7, "m", .5),)),
    "suspicious": ((_s("0 -2 4", .6, "m", .65),), (_s("-3 1", .25, "m", .6), R(.15), _s("0 6", .25, "m", .6))),
    # Suy nghĩ
    "thinking": ((_s("2 1 3", .6, "m", .55),), (_s("0 2", .18, "m", .5), R(.1), _s("4 3", .35, "m", .5))),
    "confused": ((HUH,), (_s("4 2", .15, "a", .7), R(.08), _s("2 1 11", .4, "ea", .75))),
    "doubt": ((_s("3 0 3", .5, "ea", .6),), (_s("1 5 2", .45, "m", .6), R(.06), _s("4 8", .15, "e", .55))),
    "idea": ((_fx("bell", note=24, seconds=.7), _s("7 15", .25, "a")), (_s("4", .08, "a"), R(.05), _s("7 16 14", .35, "a"), _fx("chime", notes=(19, 24)))),
    "enlightened": ((_fx("chime", notes=(12, 16, 19, 24, 28), gap=.1, level=.4), _s("5 7", .9, "oa", .5, attack=.2, release=.4)), (_s("7 12", 1.1, "a", .5, attack=.25, release=.5),)),
    "focused": ((_s("1 0", .3, "m", .45),), (_fx("puff", seconds=.35, level=.25), _s("0 2", .15, "m", .4))),
    "searching": ((_fx("puff", seconds=.1, attack=.05, high=4000, level=.3), R(.05), _fx("puff", seconds=.1, attack=.05, high=4000, level=.3), _s("4 7", .2, "m", .55)), (_s("2 5", .15, "u", .55), R(.15), _s("4 9", .2, "u", .55))),
    "loading": ((_fx("beep", notes=(7, 12, 7, 12), length=.06, gap=.08, level=.2),), (_fx("beep", notes=(0, 7, 12, 19), length=.05, gap=.04, level=.2),)),
    "calculating": ((_fx("beep", notes=(12, 17, 14, 21, 9, 19), length=.04, gap=.03, level=.2),), (_fx("beep", notes=(9, 9, 16, 12), length=.05, gap=.05, level=.2), _s("7 10", .15, "i", .6))),
    "reading": ((_s("2", .1, "u", .35), _s("3", .1, "a", .35), _s("1", .1, "u", .35), _s("4 2", .2, "m", .35)), (_s("3 5 4", .4, "m", .4),)),
    "daydream": ((_s("5 9 7 11", 1.2, "ua", .45, breath=.25, attack=.15, release=.4),), _sing((4, 9, 7), .3, "m", .45)),
    "remembering": ((_s("3 2", .5, "m", .5), R(.2), _s("3 9", .25, "a", .6)), (_s("4 3 5", .6, "m", .5),)),
    # Cơ thể
    "sleepy": ((_s("2 -1 -4", .9, "m", .5, breath=.2),), (_s("0 3 -3", .8, "ua", .45, breath=.3),)),
    "tired": ((_fx("puff", seconds=.5, attack=.3), _s("2 -6", .8, "a", .55, breath=.4)), (_s("-1 -3 -7", .8, "u", .55, breath=.3),)),
    "hungry": ((_s("-14 -11 -15 -12", .7, "o", .6, rough=.9), R(.05), _s("5 2", .35, "u", .55)), (_s("7 9 4", .5, "ma", .65), _s("-13 -15", .4, "o", .5, rough=.9))),
    "drooling": ((_s("2 7 4", .7, "ma", .7), _fx("bubbles", seconds=.3, count=3)), (_s("4 9", .4, "oa", .7, breath=.15),)),
    "eating": ((_s("7 9", .15, "m", .5), R(.05), _s("9 12 10", .25, "m", .5)), (_s("5 9 5", .35, "mia", .5),)),
    "full": ((_s("-8 -3 -10", .4, "oa", .8, rough=.8), R(.15), _s("5 3", .35, "a", .55, breath=.2)), (_s("2 5 0", .7, "ma", .6),)),
    "thirsty": ((*_laugh(3, 4, "a", 0, .12, .08, .35),), (_s("2 0", .4, "a", .5, breath=.5, rough=.2),)),
    "drinking": ((_fx("bubbles", seconds=.4, count=4), _s("7 2", .5, "a", .6, breath=.3)), (_s("4 9 7", .3, "a", .6),)),
    "cold": ((_s("7 7 7", .8, "u", .6, vibrato=1.6, speed=15),), (*(p for _ in range(5) for p in (_fx("tick", pitch=2800), R(.03))), _s("9 7", .35, "u", .6, vibrato=1.5, speed=14))),
    "hot": ((*_laugh(2, 5, "a", 0, .12, .07, .4),), (_s("4 -2", .8, "a", .55, breath=.5),)),
    "sick": ((_s("0 1 -3", .8, "ua", .55, vibrato=1, breath=.25),), (_fx("puff", seconds=.12, attack=.01, level=.6), R(.1), _fx("puff", seconds=.14, attack=.01, level=.6), _s("0 -4", .4, "u", .5))),
    "fever": ((_s("2 -1", .9, "u", .5, vibrato=.9, breath=.3),), (_s("4 3 0", .6, "m", .5, vibrato=.8), _fx("puff", seconds=.4))),
    "masked": ((_s("3 5 2", .4, "m", .4),), (_s("2", .1, "m", .4), _s("5", .1, "m", .4), _s("3 1", .2, "m", .4))),
    "nauseous": ((_s("-3 2 -5", .7, "ou", .65, rough=.5),), (_fx("bubbles", seconds=.5, count=5), _s("-4 -1 -6", .5, "u", .65, rough=.6))),
    "dizzy": ((_s("5 9 3 8 2 6 0", 1.4, "uau", .7),), (_fx("slide", start=19, end=0, seconds=.8, level=.25), _s("4 -2 3", .5, "o", .65))),
    "hypnotized": ((_s("0 1 0 1", 1.5, "uo", .5, vibrato=1.2, speed=3),), (_s("-5 -4", 1.3, "a", .5, vibrato=1, speed=2.5),)),
    "fainted": ((_s("9 -7", .8, "ua", .7), _fx("thud", pitch=110)), (_fx("chime", notes=(26, 28, 24, 28), gap=.12, level=.25),)),
    "low_battery": ((_fx("beep", notes=(7, 2), length=.14, gap=.1, level=.25), _s("2 -9", 1., "ua", .5)), (_s("0 -3 -12", 1.2, "u", .5, rough=.3),)),
    "charging": ((_fx("beep", notes=(7, 12, 16), length=.08, gap=.03, level=.25), _s("5 9", .3, "m", .55)), (_fx("slide", start=0, end=12, seconds=.6, level=.2), _s("7 11", .2, "i", .55))),
    # Hóa thân
    "cat": ((_s("3 10 9 2", .7, "miau", .85),), (_s("7 12 8", .35, "mia", .8),), (_s("5 9 11 4", 1., "miaou", .8, vibrato=.5),)),
    "dog": ((_s("2 9 -4", .13, "ao", .95, rough=.5), R(.11), _s("2 9 -4", .14, "ao", .95, rough=.5)), (_s("0 7 -5", .15, "ou", .9, rough=.5), R(.2), _s("4 9 7", .4, "u", .5))),
    "bunny": ((_s("16 19", .06, "i", .5), R(.05), _s("17 19", .06, "i", .5)), (_fx("puff", seconds=.06, attack=.02, high=5000), R(.05), _fx("puff", seconds=.06, attack=.02, high=5000), _s("14 18 16", .12, "u", .5))),
    "bear": ((_s("-13 -10 -14", .9, "oao", .95, rough=.9, breath=.15),), (_s("-12 -14", .5, "mo", .85, rough=.8),)),
    "frog": ((_s("-6 0", .14, "e", .9, rough=1), R(.03), _s("-3 4", .18, "ea", .9, rough=1)), (_s("-8 -6 -2", .3, "oe", .9, rough=1),)),
    "chick": ((_s("19 24 20", .07, "i", .6), R(.06), _s("19 24 20", .07, "i", .6), R(.06), _s("20 25 19", .09, "i", .6)), (_s("21 26 22", .08, "i", .6), R(.12), _s("19 24", .07, "i", .6))),
    "king": ((*_sing((-5, -5, 0), .15, "a"), _s("4 4", .45, "a")), (_s("-5 -2 -7", .6, "ma", .8),)),
    "angel": ((_s("12 12", 1.2, "a", .45, attack=.3, release=.5), _fx("chime", notes=(24, 28, 31), level=.25)), (*_sing((12, 16, 19), .35, "a", .4),)),
    "devil": (_laugh(-8, 6, "a", .8, .15, .07, .9), (_s("-9 -4 -12", .8, "a", .9, rough=.8),)),
    "wizard": ((_s("-3 2 9", .5, "uoa", .7), _fx("chime", notes=(31, 28, 24, 28, 33), gap=.05, level=.35)), (_fx("chime", notes=(19, 24, 28, 31, 36), gap=.04, level=.35), _s("7 11", .2, "a"))),
    "pirate": ((_s("-7 -3 -8", .8, "a", .95, rough=.8),), (_s("-5 0", .2, "o", rough=.5), R(.07), _s("-3 -7", .5, "a", .9, rough=.7))),
    "ninja": ((_fx("puff", seconds=.14, low=1800, high=7000, attack=.04), R(.05), _s("7 12", .09, "ia", .8)), (_fx("puff", seconds=.1, low=2500, high=8000, attack=.03), R(.06), _fx("puff", seconds=.12, low=1800, high=7000, attack=.03))),
    "detective": ((_s("-2 0 -3", .5, "m", .7), R(.12), _s("2 9", .18, "a", .7)), (_s("0 2 -1 3", .8, "m", .65),)),
    "gentleman": ((_s("-4 -3", .12, "m", .7), R(.06), _s("-2 2 -4", .5, "o", .7)), (_s("0 -5", .25, "o", .7), R(.05), *_laugh(-3, 3, "o", 0, .12, .08, .6))),
    "chef": ((_s("2 9 5", .5, "ma", .8), _fx("pop", pitch=800)), (_fx("bell", note=26, seconds=.5), _s("5 12", .2, "o"))),
    "graduate": ((_s("5", .2, "a"), _s("5", .1, "a"), _s("9 9", .2, "a"), _s("12 14", .4, "ea")), (_s("2 12 10", .7, "ea", .85), _fx("chime", notes=(17, 21), level=.35))),
    "santa": ((_s("-5 -7", .2, "o", .9), R(.12), _s("-5 -7", .2, "o", .9), R(.12), _s("-5 -8", .35, "o", .9)), (*(p for _ in range(4) for p in (_fx("bell", note=31, seconds=.25, level=.4),)), _s("2 5", .3, "o"))),
    "vampire": ((*_laugh(-5, 4, "a", -1, .16, .08, .8),), (_s("-7 0 -9", 1.1, "ea", .75, breath=.3, vibrato=.7),)),
    "cute": ((_s("9 14 12", .3, "iu", .65),), (_s("12 9", .1, "i", .6), R(.04), _s("12 16 14", .28, "ia", .6))),
    "nerd": ((_s("4 5", .1, "m", .6), R(.06), _s("5 7 5 9", .4, "e", .65, breath=.15)), (*_laugh(7, 4, "e", 0, .07, .05, .6), _fx("puff", seconds=.12, attack=.08))),
    "alien": ((_s("0 12 0 12 0 12", .9, "iu", .7, rough=.3),), (_fx("slide", start=0, end=19, seconds=.2), _fx("slide", start=19, end=5, seconds=.2), _s("14 2 16", .4, "ui", .65, vibrato=1.5, speed=14))),
    # Hoạt động
    "music": (_sing((5, 7, 9, 12, 9), .17, "a", .6), _sing((12, 9, 7, 9, 5), .17, "u", .6), _sing((5, 9, 5, 12), .2, "m", .6)),
    "dj": ((_s("-3 0", .1, "e", rough=.4), _fx("slide", start=12, end=-5, seconds=.1), _fx("slide", start=-5, end=14, seconds=.12), _s("0 5", .2, "e")), (_s("0", .12, "o"), R(.1), _s("0 7", .25, "o"))),
    "singing": ((*_sing((0, 4, 7), .25, "a"), _s("12 12 12", .9, "a", .8, vibrato=.7)), (*_sing((9, 7, 4, 7), .28, "ua"), _s("5 5", .8, "a", .8, vibrato=.7)), (*_sing((7, 12, 11), .3, "a"), _s("9 7", .8, "oa", .8, vibrato=.7))),
    "gaming": ((_fx("beep", notes=(12, 16, 19, 24), length=.05, gap=.01, level=.22), _s("7 12", .12, "e")), (_fx("beep", notes=(19, 24), length=.07, gap=.01, level=.22), _s("5 2", .15, "a", .7)), (_fx("beep", notes=(7, 3, -2), length=.09, gap=.02, level=.22), _s("4 9 2", .3, "a", .7))),
    "workout": ((_s("-2 1", .3, "u", .8, rough=.5), _fx("puff", seconds=.35, level=.5)), (_s("-4 2 3", .5, "i", .8, rough=.6),)),
    "selfie": ((_s("5 9", .3, "ei", .75),), (_s("7", .1, "i"), R(.06), _s("12 14", .25, "i"))),
    "football": ((_s("4 12", .16, "o"),), (_s("5 9", .1, "a"), R(.04), _s("7 14 12", .3, "ea"))),
    "rich": ((_fx("chime", notes=(28, 33), gap=.07, level=.5), _s("5 12 9", .4, "a")), (*_laugh(7, 4, "e", .5, .1, .05, .7), _fx("chime", notes=(31, 31, 36), gap=.06, level=.4))),
    "hacker": ((_fx("beep", notes=(5, 12, 5, 17, 0), length=.03, gap=.02, level=.2), _s("-2 1", .2, "e", .6)), (*(p for _ in range(6) for p in (_fx("tick", pitch=1300), R(.03))), _fx("beep", notes=(24,), length=.1, level=.18))),
    "glitch": ((_fx("zap"), _s("7 7", .08, "a"), _fx("zap", seconds=.15), _s("-9 14", .12, "i")), (_s("5", .06, "e"), R(.02), _s("5", .06, "e"), R(.02), _s("5", .06, "e"), _fx("zap", seconds=.25))),
    "rainy": ((_s("2 5 3", .5, "u", .5),), _sing((4, 7, 4), .25, "m", .45)),
    "spring": ((_s("7 11 9", .6, "a", .5, breath=.2),), (_fx("puff", seconds=.5, attack=.35, level=.25), _s("9 5", .5, "a", .5, breath=.3))),
    "butterfly": ((_s("7 12", .15, "u", .6), R(.06), _s("9 16", .2, "ui", .6)), (_s("5 11 9", .5, "oa", .55),)),
    "balloon": ((_s("4 14", .5, "u", .7),), (_s("9 12", .15, "i", .7), _fx("pop", pitch=700, level=.6), _s("12 16", .2, "a", .7))),
    "bubbles": ((_fx("puff", seconds=.5, low=600, high=2500, attack=.1, level=.3), _fx("bubbles", seconds=.6, count=5)), (_s("9 14", .15, "u", .55), _fx("bubbles", seconds=.4, count=4))),
    "stargazing": ((_s("5 4 9", 1., "ua", .45, breath=.2, attack=.15, release=.4),), (_fx("chime", notes=(31, 36, 33), gap=.18, level=.22), _s("7 5", .4, "a", .4))),
}

CUES = {
    "love": (Cue(1.0, .05, (_fx("heartbeat", level=.55),)),),
    "crush": (Cue(1.0, .05, (_fx("heartbeat", level=.55),)),),
    "petted": (Cue(1.9, 0, (_fx("purr"),)),),
    "cuddle": (Cue(1.9, 0, (_fx("purr", level=.4),)),),
    "gloomy": (Cue(2.2, 0, (_fx("rain", level=.22),)),),
    "rainy": (Cue(2.2, 0, (_fx("rain"),)),),
    "rage": (Cue(2.0, 0, (_fx("fire"),)),),
    "impatient": (Cue(.5, 0, (_fx("tick"),)),),
    "spooked": (Cue(2.2, 0, (_fx("wind", low=300, high=700, level=.25),)),),
    "cold": (Cue(2.2, 0, (_fx("wind"),)),),
    "yawn": (Cue(4.6, .15, (_fx("puff", seconds=.9, attack=.7, level=.3), _s("3 9 7 -4", 1.7, "oam", .65, breath=.3, attack=.3, release=.5))),),
    "sleep": (Cue(3.6, 0, (_s("-16 -15 -17", 1.2, "o", .4, rough=.8, breath=.45, attack=.4, release=.4), R(.3), _s("7 5", .8, "u", .22, breath=.6, attack=.2, release=.5))),),
    "eating": (Cue(.72, .1, (_fx("crunch"),)),),
    "drinking": (Cue(.72, .1, (_fx("bubbles", seconds=.16, count=2, level=.4),)),),
    "sneeze": (Cue(2.6, 0, (_s("2 7", .35, "a", .6, breath=.35), R(.12), _s("5 12", .6, "a", .7, breath=.35, attack=.2))),
               Cue(2.6, 1.28, (_s("14 5", .09, "a", .9), _fx("puff", seconds=.4, low=1500, high=7000, attack=.01, level=.75)))),
    "hiccup": (Cue(1.5, .05, (_s("5 17", .09, "i", .8),)),),
    "dj": (Cue(1.04, 0, (_fx("thud", pitch=75),)), Cue(.52, .26, (_fx("puff", seconds=.06, low=5000, high=12000, attack=.003, level=.25),)),
           Cue(1.04, .52, (_fx("crunch", grains=12, seconds=.05, level=.4),))),
    "workout": (Cue(1.6535, .05, (_fx("puff", seconds=.45, attack=.3, level=.25),)),),
    "selfie": (Cue(1.9, 0, (_fx("tick", pitch=1700, level=.5), R(.04), _fx("tick", pitch=900, level=.5))),),
    "football": (Cue(.924, 0, (_fx("thud", pitch=170, level=.6),)),),
    "reading": (Cue(2.6, 0, (_fx("puff", seconds=.28, low=2200, high=8000, attack=.12, level=.2),)),),
    "santa": (Cue(.68, 0, (_fx("bell", note=33, seconds=.3, level=.16),)),),
}
POKE = (_fx("pop", pitch=650, level=.45),)
TOUCH_SOUNDS = {"poke": POKE}


def render(phrase, rate, rng):
    """Biến một câu kêu thành âm thanh, mỗi lần hơi khác nhau."""
    shift, tempo = rng.uniform(-1.3, 1.3), rng.uniform(0.88, 1.13)
    parts = []
    for part in phrase:
        if isinstance(part, Rest):
            parts.append(np.zeros(int(part.seconds * tempo * rng.uniform(0.85, 1.2) * rate)))
        elif isinstance(part, Say):
            notes = [n + shift + rng.uniform(-0.35, 0.35) for n in part.notes]
            sound = synth.say(rate, rng, notes, part.seconds * tempo, part.vowels, **part.options)
            parts.append(part.level * rng.uniform(0.88, 1.0) * sound)
        else:
            parts.append(getattr(synth, part.name)(rate, rng, **part.options))
    return np.clip(np.concatenate(parts), -1, 1)
