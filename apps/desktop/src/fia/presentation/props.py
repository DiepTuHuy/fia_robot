"""Chi tiết phụ quanh khuôn mặt: nước mắt, tim bay, Zzz, kính râm...

Mỗi hàm nhận (painter, t, amount). amount chạy 0-1 khi hiện ra và biến mất.
"""
import math

from fia.presentation.painter import fade
from fia.presentation.shapes import HEART, STAR, place

PINK = (255, 92, 138)
WATER = (92, 178, 255)
YELLOW = (255, 214, 74)
WHITE = (255, 255, 255)
RED = (255, 62, 48)
GRAY = (170, 176, 186)


def _life(t, period, phase):
    """Vòng đời 0-1 của một hạt."""
    return (t / period + phase) % 1.0


def _bell(life):
    return math.sin(math.pi * life) ** 0.6


def _drop(painter, x, y, size, color):
    painter.circle(x, y, size, color)
    painter.blob([(x - size * 0.75, y - size * 0.5), (x + size * 0.75, y - size * 0.5),
                  (x, y - size * 2.0)], size * 0.12, color)


def tears(painter, t, amount):
    for x in (70, 170):
        # Dòng nước mắt dài dần theo amount, có gợn chạy xuống
        points = [(x + 1.6 * math.sin(i * 0.9 - t * 11), 136 + i * 9 * amount) for i in range(11)]
        painter.stroke(points, 13 * amount, fade(WATER, amount * 0.9))
        for phase in (0.0, 0.5):
            life = _life(t, 0.7, phase)
            painter.circle(x + 13 * math.copysign(life, x - 120), 226 - 18 * math.sin(math.pi * life),
                           3.2 * amount * (1 - life * 0.5), fade(WATER, amount))


def joy(painter, t, amount):
    for side in (-1, 1):
        for phase in (0.0, 0.5):
            life = _life(t, 0.9, phase)
            _drop(painter, 120 + side * (84 + 18 * life), 112 + 46 * life * life - 14 * life,
                  5 * amount * _bell(life), fade(WATER, amount))


def sweat(painter, t, amount):
    for x, y, phase in ((194, 48, 0.0), (44, 60, 0.55)):
        life = _life(t, 1.5, phase)
        _drop(painter, x, y + 34 * life * life, 7 * amount * _bell(life), fade(WATER, amount))


def hearts(painter, t, amount):
    for i, (x, phase) in enumerate(((36, 0.0), (202, 0.33), (120, 0.62), (176, 0.85), (66, 0.5))):
        life = _life(t, 2.6, phase)
        size = (9 + 3 * (i % 2)) * amount * _bell(life)
        painter.blob(place(HEART, x + 7 * math.sin(t * 2.2 + i), 205 - 180 * life, size, size,
                           0.25 * math.sin(t * 2 + i)), size * 0.12, fade(PINK, amount * _bell(life)))


def sparkles(painter, t, amount):
    for x, y, size, phase in ((30, 46, 11, 0.0), (208, 38, 13, 0.4), (214, 168, 9, 0.7), (26, 176, 9, 0.2),
                              (120, 24, 9, 0.55)):
        s = size * amount * math.sin(math.pi * _life(t, 1.4, phase))
        if s > 0.6:
            q = s * 0.2
            painter.blob([(x, y - s), (x + q, y - q), (x + s, y), (x + q, y + q),
                          (x, y + s), (x - q, y + q), (x - s, y), (x - q, y - q)], 0.6,
                         fade(YELLOW, amount))


def blush(painter, t, amount):
    pulse = 0.85 + 0.15 * math.sin(t * 2.6)
    for x in (44, 178):
        for i in range(3):
            painter.stroke([(x + i * 9 + 3, 156), (x + i * 9 - 2, 166)], 4.4 * amount,
                           fade(PINK, amount * pulse))


def exclaim(painter, t, amount):
    y = 34 - 3 * abs(math.sin(t * 5))
    painter.stroke([(212, y), (209, y + 22 * amount)], 8 * amount, fade(YELLOW, amount))
    painter.circle(207, y + 36, 4.6 * amount, fade(YELLOW, amount))


def question(painter, t, amount):
    x, y, s = 204, 40 + 3 * math.sin(t * 2.6), amount
    arc = [(x + 10 * s * math.cos(a), y + 10 * s * math.sin(a))
           for a in (math.pi + i * math.pi * 1.35 / 12 for i in range(13))]
    painter.stroke(arc + [(x, y + 18 * s)], 6 * s, fade(YELLOW, amount))
    painter.circle(x, y + 29 * s, 3.8 * s, fade(YELLOW, amount))


def dots(painter, t, amount):
    for i in range(3):
        lift = max(0.0, math.sin(t * 5.2 - i * 0.9))
        painter.circle(172 + i * 17, 38 - 7 * lift, (4 + 1.6 * lift) * amount,
                       fade(WHITE, amount * (0.5 + 0.5 * lift)))


def vein(painter, t, amount):
    s = 11 * amount * (1 + 0.14 * math.sin(t * 9))
    x, y = 206, 44
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        painter.stroke([(x + sx * s, y + sy * s * 0.35), (x + sx * s * 0.42, y + sy * s * 0.42),
                        (x + sx * s * 0.35, y + sy * s)], 4.2 * amount, fade(RED, amount))


def steam(painter, t, amount):
    for side in (-1, 1):
        for phase in (0.0, 0.33, 0.66):
            life = _life(t, 0.9, phase)
            painter.circle(120 + side * (88 + 22 * life), 62 - 34 * life,
                           (4 + 8 * life) * amount, fade(GRAY, amount * (1 - life)))


def zzz(painter, t, amount):
    for phase in (0.0, 0.33, 0.66):
        life = _life(t, 3.6, phase)
        s = (5 + 8 * life) * amount
        x, y = 166 + 46 * life + 4 * math.sin(life * 9), 84 - 66 * life
        painter.stroke([(x - s, y - s), (x + s, y - s), (x - s, y + s), (x + s, y + s)],
                       (2 + 2.4 * life) * amount, fade(WHITE, amount * _bell(life)))


def orbit(painter, t, amount):
    for i in range(4):
        angle = t * 3.4 + i * math.tau / 4
        depth = 0.75 + 0.25 * math.sin(angle)
        size = 10 * depth * amount
        painter.blob(place(STAR, 120 + 82 * math.cos(angle), 34 + 13 * math.sin(angle), size, size,
                           t * 2), size * 0.12, fade(YELLOW, amount * depth))


def notes(painter, t, amount):
    for i, (x, phase) in enumerate(((34, 0.0), (206, 0.5), (190, 0.0), (52, 0.5))):
        life = _life(t, 2.4, phase + 0.12 * i)
        s = amount * _bell(life)
        nx, ny = x + 8 * math.sin(t * 2.4 + i * 2), 190 - 150 * life
        color = fade((WATER, YELLOW, PINK, WHITE)[i], s)
        painter.circle(nx, ny, 5.4 * s, color)
        painter.stroke([(nx + 4.4 * s, ny), (nx + 4.4 * s, ny - 20 * s), (nx + 13 * s, ny - 14 * s)],
                       3 * s, color)


def glasses(painter, t, amount):
    # Kính trượt từ trên xuống
    y = 112 + 3 * math.sin(math.tau * t / 1.6) - 130 * (1 - amount) ** 2
    frame, lens = (232, 236, 242), (22, 26, 36)
    for x in (74, 166):
        shape = [(x - 34, y - 19), (x + 34, y - 19), (x + 28, y + 15), (x - 28, y + 15)]
        painter.blob(shape, 9, frame)
        painter.blob([(px + (x - px) * 0.05, py + (y - py) * 0.05) for px, py in shape], 5.5, lens)
        # Vệt sáng chạy ngang tròng kính
        sweep = _life(t, 2.8, 0.0) * 2.2
        if sweep < 1:
            gx = x - 24 + 48 * sweep
            painter.stroke([(gx + 7, y - 17), (gx - 7, y + 13)], 6, fade(WHITE, 0.75 * _bell(sweep)))
    painter.stroke([(106, y - 16), (134, y - 16)], 8, frame)


def listening(painter, t, amount):
    for side in (-1, 1):
        for i in range(3):
            level = 0.5 + 0.5 * math.sin(t * 7 - i * 1.2)
            height = (4 + 10 * level) * amount
            x = 120 + side * (97 + i * 8)
            painter.stroke([(x, 120 - height), (x, 120 + height)], 4 * amount,
                           fade(WATER, amount * (1 - i * 0.25)))


PROPS = {f.__name__: f for f in (
    tears, joy, sweat, hearts, sparkles, blush, exclaim, question, dots, vein, steam, zzz, orbit,
    notes, glasses, listening,
)}
BEHIND_EYES = {"hearts", "tears", "notes", "sparkles", "steam"}
