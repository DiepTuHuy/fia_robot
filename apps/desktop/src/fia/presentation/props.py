"""Chi tiết phụ quanh khuôn mặt: nước mắt, tim bay, mũ, tai, đồ ăn, thời tiết...

Mỗi hàm nhận (painter, t, amount). amount chạy 0-1 khi hiện ra và biến mất.
"""
import math

from fia.presentation.painter import fade
from fia.presentation.shapes import HEART, STAR, place

PINK = (255, 92, 138)
LIGHT_PINK = (255, 170, 196)
WATER = (92, 178, 255)
YELLOW = (255, 214, 74)
ORANGE = (255, 146, 56)
WHITE = (255, 255, 255)
RED = (255, 62, 48)
GREEN = (120, 214, 104)
PURPLE = (166, 120, 255)
BROWN = (176, 112, 62)
GRAY = (170, 176, 186)
DARK = (30, 34, 44)
BLACK = (0, 0, 0)
CONFETTI = (PINK, YELLOW, WATER, GREEN, PURPLE, ORANGE)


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
    for x, y in painter.eyes:
        # Dòng nước mắt dài dần theo amount, có gợn chạy xuống
        step = (236 - y - 12) / 10 * amount
        points = [(x + 1.6 * math.sin(i * 0.9 - t * 11), y + 12 + i * step) for i in range(11)]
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
    # Kính trượt từ trên xuống, bám theo mắt
    frame, lens = (232, 236, 242), (22, 26, 36)
    drop = -130 * (1 - amount) ** 2
    centers = [(x, y - 4 + drop) for x, y in painter.eyes]
    painter.stroke([(centers[0][0] + 30, centers[0][1] - 16), (centers[1][0] - 30, centers[1][1] - 16)],
                   8, frame)
    for x, y in centers:
        shape = [(x - 34, y - 19), (x + 34, y - 19), (x + 28, y + 15), (x - 28, y + 15)]
        painter.blob(shape, 9, frame)
        painter.blob(shape, 5, lens)
        # Vệt sáng chạy ngang tròng kính
        sweep = _life(t, 2.8, 0.0) * 2.2
        if sweep < 1:
            gx = x - 24 + 48 * sweep
            painter.stroke([(gx + 7, y - 17), (gx - 7, y + 13)], 6, fade(WHITE, 0.75 * _bell(sweep)))


def listening(painter, t, amount):
    for side in (-1, 1):
        for i in range(3):
            level = 0.5 + 0.5 * math.sin(t * 7 - i * 1.2)
            height = (4 + 10 * level) * amount
            x = 120 + side * (97 + i * 8)
            painter.stroke([(x, 120 - height), (x, 120 + height)], 4 * amount,
                           fade(WATER, amount * (1 - i * 0.25)))


def _arc(x, y, radius, start, end, count=14, squeeze=1.0):
    return [(x + radius * math.cos(start + (end - start) * i / (count - 1)),
             y + squeeze * radius * math.sin(start + (end - start) * i / (count - 1)))
            for i in range(count)]


def _heart(painter, x, y, size, color, angle=0.0):
    if size > 0.6:
        painter.blob(place(HEART, x, y, size, size, angle), size * 0.12, color)


def _star(painter, x, y, size, color, angle=0.0):
    if size > 0.6:
        painter.blob(place(STAR, x, y, size, size, angle), size * 0.12, color)


def _scatter(i, span, salt=0.0):
    """Số giả ngẫu nhiên cố định cho hạt thứ i."""
    return (math.sin(i * 12.9898 + salt * 78.233) * 43758.5453) % 1.0 * span


# --- Trời, thời tiết -------------------------------------------------------

def _cloud(painter, x, y, size, color):
    for dx, dy, r in ((-1.1, 0.25, 0.62), (-0.35, -0.2, 0.85), (0.5, -0.05, 0.72), (1.15, 0.3, 0.55)):
        painter.circle(x + dx * size, y + dy * size, r * size, color)
    painter.stroke([(x - 1.1 * size, y + 0.45 * size), (x + 1.15 * size, y + 0.45 * size)],
                   0.8 * size, color)


def rain(painter, t, amount):
    for i in range(12):
        life = _life(t, 0.75, _scatter(i, 1))
        x = 62 + i * 10.5
        if life < 0.95:
            painter.stroke([(x - 5 * life, 46 + 170 * life), (x - 5 * life - 1.5, 55 + 170 * life)],
                           2.6 * amount, fade(WATER, amount * (1 - life * 0.6)))
    _cloud(painter, 120 + 6 * math.sin(t * 0.8), 28 - 50 * (1 - amount), 25, GRAY)


def drizzle(painter, t, amount):
    for i in range(18):
        life = _life(t, 0.8, _scatter(i, 1))
        x, y = 4 + i * 13.6, -8 + 250 * life
        painter.stroke([(x, y), (x - 2, y + 10)], 2.4 * amount, fade(WATER, amount * 0.75))


def snow(painter, t, amount):
    for i in range(20):
        life = _life(t, 4.5 + _scatter(i, 2, 3), _scatter(i, 1))
        painter.circle(_scatter(i, 240, 1) + 10 * math.sin(t * 1.4 + i), -5 + 250 * life,
                       (1.6 + _scatter(i, 2.6, 2)) * amount, fade(WHITE, amount * 0.9))


def petals(painter, t, amount):
    for i in range(11):
        life = _life(t, 4.6 + _scatter(i, 2, 3), _scatter(i, 1))
        x = _scatter(i, 230, 1) + 22 * math.sin(t * 1.1 + i) + 5
        painter.ellipse(x, -8 + 256 * life, 6.5 * amount, 3.6 * amount,
                        fade(LIGHT_PINK if i % 3 else PINK, amount), t * 1.7 + i)


def sun(painter, t, amount):
    x, y = 208, 32 - 60 * (1 - amount)
    for i in range(8):
        angle = t * 0.7 + i * math.tau / 8
        reach = 24 + 3 * math.sin(t * 5 + i)
        painter.stroke([(x + 18 * math.cos(angle), y + 18 * math.sin(angle)),
                        (x + reach * math.cos(angle), y + reach * math.sin(angle))], 4.4, YELLOW)
    painter.circle(x, y, 13, ORANGE)


def rays(painter, t, amount):
    for i in range(14):
        angle = t * 0.45 + i * math.tau / 14
        inner, outer = 100 + 3 * math.sin(t * 4 + i * 2), 112 + 7 * math.sin(t * 4 + i * 2)
        painter.stroke([(120 + inner * math.cos(angle), 118 + inner * math.sin(angle)),
                        (120 + outer * math.cos(angle), 118 + outer * math.sin(angle))],
                       5 * amount, fade(YELLOW, amount))


def lightning(painter, t, amount):
    for side, phase in ((-1, 0.0), (1, 0.45)):
        life = _life(t, 1.1, phase)
        flash = amount * (1 if life < 0.12 or 0.2 < life < 0.45 else 0.25)
        x = 120 + side * 98
        painter.blob([(x + 5, 16), (x - 11, 48), (x - 1, 48), (x - 7, 78), (x + 12, 40), (x + 2, 40)],
                     1.4, fade(YELLOW, flash))


def night(painter, t, amount):
    for i in range(16):
        twinkle = 0.45 + 0.55 * math.sin(t * (1.5 + _scatter(i, 2)) + i)
        painter.circle(_scatter(i, 232, 1) + 4, _scatter(i, 72, 2) + 5,
                       (1 + _scatter(i, 1.6, 4)) * amount, fade(WHITE, amount * max(0.15, twinkle)))
    life = _life(t, 3.4, 0.0) * 3.4
    if life < 0.8:
        x, y = 30 + 210 * life, 12 + 66 * life
        painter.stroke([(x - 34, y - 11), (x, y)], 2.6 * amount, fade(YELLOW, amount * _bell(life / 0.8)))
        _star(painter, x, y, 6 * amount, fade(YELLOW, amount * _bell(life / 0.8)))


# --- Ăn mừng ---------------------------------------------------------------

def confetti(painter, t, amount):
    for i in range(22):
        life = _life(t, 2.4 + _scatter(i, 1.4, 3), _scatter(i, 1))
        x, y = _scatter(i, 236, 1) + 9 * math.sin(t * 3 + i), -8 + 256 * life
        turn = math.sin(t * 6 + i)
        painter.stroke([(x - 4, y - 3 * turn), (x + 4, y + 3 * turn)], 4.6 * amount,
                       fade(CONFETTI[i % 6], amount))


def fireworks(painter, t, amount):
    for x, y, phase, color in ((44, 44, 0.0, PINK), (196, 36, 0.37, YELLOW), (120, 24, 0.7, WATER)):
        life = _life(t, 1.7, phase)
        reach = 34 * (1 - (1 - life) ** 3)
        for i in range(9):
            angle = i * math.tau / 9
            dx, dy = math.cos(angle), math.sin(angle)
            painter.stroke([(x + dx * reach * 0.6, y + dy * reach * 0.6 + 8 * life * life),
                            (x + dx * reach, y + dy * reach + 8 * life * life)],
                           3.8 * amount * (1 - life), fade(color, amount * (1 - life * 0.6)))


def balloons(painter, t, amount):
    for i, (x, color) in enumerate(((30, RED), (208, WATER), (184, YELLOW))):
        life = _life(t, 6.0, i * 0.34)
        bx, by = x + 7 * math.sin(t * 1.3 + i * 2), 262 - 310 * life
        painter.stroke([(bx + 3 * math.sin(t * 2 + k * 0.8 + i), by + 18 + k * 6) for k in range(6)],
                       1.6 * amount, fade(GRAY, amount))
        painter.ellipse(bx, by, 14 * amount, 17 * amount, fade(color, amount))
        painter.ellipse(bx - 5, by - 6, 3 * amount, 5 * amount, fade(WHITE, amount), 0.4)


def soap_bubbles(painter, t, amount):
    for i in range(8):
        life = _life(t, 3.4 + _scatter(i, 1.4, 2), _scatter(i, 1))
        x = painter.mouth[0] + (_scatter(i, 220, 1) - 110) * life
        y = painter.mouth[1] - 175 * life
        radius = (5 + _scatter(i, 9, 3)) * min(1, life * 3) * amount
        if life < 0.95:
            painter.stroke(_arc(x, y, radius, 0, math.tau, 20), 1.8, fade((150, 220, 255), amount), True)
            painter.circle(x - radius * 0.4, y - radius * 0.4, radius * 0.2, fade(WHITE, amount))


def cake(painter, t, amount):
    y = 214 + 50 * (1 - amount)
    painter.blob([(84, y), (156, y), (156, y + 24), (84, y + 24)], 5, LIGHT_PINK)
    painter.stroke([(82 + i * 7.6, y - 1 + 3 * math.sin(i * 1.6)) for i in range(11)], 8, WHITE)
    for i, x in enumerate((100, 120, 140)):
        painter.stroke([(x, y - 7), (x, y - 17)], 4.5, CONFETTI[i + 2])
        flicker = math.sin(t * 13 + i * 2)
        painter.ellipse(x + flicker, y - 26, 3.2, 6 + flicker, ORANGE)
        painter.ellipse(x + flicker, y - 24, 1.6, 3, YELLOW)


def trophy(painter, t, amount):
    x, y = 120, 40 - 70 * (1 - amount) + 3 * math.sin(t * 3)
    for side in (-1, 1):
        painter.stroke(_arc(x + side * 17, y - 7, 9, -1.4, 1.6 if side > 0 else -4.6), 4.4, ORANGE)
    painter.blob([(x - 16, y - 20), (x + 16, y - 20), (x + 11, y + 2), (x, y + 9), (x - 11, y + 2)], 3, YELLOW)
    painter.stroke([(x, y + 8), (x, y + 18)], 6, YELLOW)
    painter.stroke([(x - 10, y + 21), (x + 10, y + 21)], 6, ORANGE)
    _star(painter, x, y - 8, 7, WHITE)


# --- Đội trên đầu, đeo trên mặt (bám theo đầu) -----------------------------

def crown(painter, t, amount):
    y = 58
    painter.blob([(82, y), (78, y - 30), (99, y - 14), (120, y - 38), (141, y - 14), (162, y - 30), (158, y)],
                 4, YELLOW)
    for x, top, color in ((78, 32, RED), (120, 40, WATER), (162, 32, RED)):
        painter.circle(x, y - top, 4.6, color)


def halo(painter, t, amount):
    y = 38 + 3 * math.sin(t * 2.2)
    painter.stroke(_arc(120, y, 40, 0, math.tau, 40, 0.28), 6.5, YELLOW, True)


def wings(painter, t, amount):
    flap = 0.22 * math.sin(t * 5)
    for side in (-1, 1):
        for i, length in enumerate((38, 32, 24)):
            angle = -0.65 + i * 0.5 + flap
            x, y = 120 + side * 84, 122 + i * 9
            painter.stroke([(x, y), (x + side * length * math.cos(angle), y + length * math.sin(angle))],
                           12 - i, WHITE if i % 2 == 0 else (214, 226, 246))


def horns(painter, t, amount):
    for side in (-1, 1):
        x = 120 + side * 50
        painter.blob([(x - side * 13, 70), (x + side * 13, 70), (x + side * 19, 48), (x + side * 13, 28), (x + side * 4, 46)],
                     3, RED)


def devil_tail(painter, t, amount):
    points = [(196 + i * 4, 206 - 26 * math.sin(i * 0.42 + math.sin(t * 3) * 0.3)) for i in range(9)]
    painter.stroke(points, 5.5 * amount, RED)
    x, y = points[-1]
    painter.blob([(x - 8, y - 2), (x + 2, y - 15), (x + 9, y + 1)], 1.6 * amount, RED)


def party_hat(painter, t, amount):
    painter.blob([(92, 62), (148, 62), (120, 10)], 3, PURPLE)
    for x, y, color in ((112, 50, YELLOW), (130, 52, PINK), (121, 32, WATER)):
        painter.circle(x, y, 4.4, color)
    painter.circle(120 + 2 * math.sin(t * 9), 9, 7.5, YELLOW)


def santa_hat(painter, t, amount):
    swing = 5 * math.sin(t * 3)
    painter.blob([(76, 58), (164, 58), (150, 24), (178, 32 + swing), (186, 44 + swing), (150, 12), (108, 14)],
                 3, RED)
    painter.stroke([(74, 62), (166, 62)], 17, WHITE)
    painter.circle(186, 48 + swing, 9.5, WHITE)


def nightcap(painter, t, amount):
    swing = 4 * math.sin(t * 1.7)
    painter.blob([(80, 60), (160, 60), (148, 26), (184, 48 + swing), (150, 14), (112, 18)], 3, (96, 120, 220))
    painter.stroke([(78, 63), (162, 63)], 13, (206, 216, 250))
    painter.circle(187, 53 + swing, 7.5, YELLOW)


def wizard_hat(painter, t, amount):
    tip = 6 * math.sin(t * 2)
    painter.blob([(84, 60), (156, 60), (134, 20), (146 + tip, 2), (110, 16)], 3, PURPLE)
    painter.stroke([(62, 64), (178, 64)], 11, (128, 84, 222))
    _star(painter, 116, 40, 8, YELLOW, t)
    _star(painter, 138, 52, 5, YELLOW, -t)


def chef_hat(painter, t, amount):
    for x, y, r in ((92, 32, 17), (120, 24, 20), (148, 32, 17)):
        painter.circle(x, y, r + math.sin(t * 2 + x) * 0.6, WHITE)
    painter.blob([(88, 38), (152, 38), (150, 60), (90, 60)], 3, WHITE)
    painter.stroke([(90, 62), (150, 62)], 5, GRAY)


def grad_cap(painter, t, amount):
    swing = 4 * math.sin(t * 3)
    painter.blob([(90, 42), (150, 42), (146, 62), (94, 62)], 3, (70, 86, 140))
    painter.blob([(120, 14), (184, 36), (120, 56), (56, 36)], 2, (98, 118, 190))
    painter.stroke([(120, 36), (172, 42), (174 + swing, 66)], 3.4, YELLOW)
    painter.stroke([(174 + swing, 68), (174 + swing * 1.4, 78)], 7, YELLOW)


def pirate_hat(painter, t, amount):
    painter.blob([(60, 60), (84, 28), (120, 12), (156, 28), (180, 60), (120, 48)], 4, (74, 78, 96))
    painter.circle(120, 31, 8.5, WHITE)
    painter.stroke([(106, 44), (134, 38)], 3.6, WHITE)
    painter.stroke([(106, 38), (134, 44)], 3.6, WHITE)
    for x in (117, 123):
        painter.circle(x, 30, 1.9, DARK)


def eye_patch(painter, t, amount):
    x, y = painter.eyes[1]
    painter.stroke([(x - 160, y - 50), (x + 56, y - 14)], 5, (92, 96, 116))
    painter.blob([(x - 28, y - 20), (x + 28, y - 20), (x + 22, y + 14), (x, y + 26), (x - 22, y + 14)], 7,
                 (74, 78, 96))


def ninja_band(painter, t, amount):
    painter.stroke([(16, 74), (224, 74)], 21, RED)
    painter.blob([(98, 67), (142, 67), (142, 81), (98, 81)], 3, GRAY)
    wave = 5 * math.sin(t * 6)
    painter.stroke([(222, 74), (236, 86 + wave), (238, 104 - wave)], 9, RED)


def headphones(painter, t, amount):
    pulse = 1.2 * math.sin(t * 10)
    painter.stroke(_arc(120, 112, 102, -math.pi + 0.18, -0.18, 30, 0.88), 9, GRAY)
    for side in (-1, 1):
        x = 120 + side * 104
        painter.ellipse(x, 120, 12 + pulse * 0.4, 25 + pulse, PURPLE)
        painter.ellipse(x - side * 7, 120, 6, 19, WHITE)


def round_glasses(painter, t, amount):
    (lx, ly), (rx, ry) = painter.eyes
    painter.stroke([(lx + 42, ly), (rx - 42, ry)], 5, ORANGE)
    for x, y in painter.eyes:
        painter.stroke(_arc(x, y, 42, 0, math.tau, 40), 5.5, ORANGE, True)


def monocle(painter, t, amount):
    x, y = painter.eyes[1]
    painter.stroke(_arc(x, y, 41, 0, math.tau, 40), 5, YELLOW, True)
    painter.stroke([(x + 38, y + 16 + k * 9) if k else (x + 36, y + 18) for k in range(7)], 2.4, YELLOW)


def mustache(painter, t, amount):
    x, y = painter.mouth
    twitch = 1.5 * math.sin(t * 4)
    for side in (-1, 1):
        steps = [i / 12 for i in range(13)]
        top = [(x + side * 36 * u, y - 11 - 5 * math.sin(math.pi * u) - (9 + twitch) * u ** 3) for u in steps]
        low = [(x + side * 36 * u, y - 7 + 6 * math.sin(math.pi * u) - (12 + twitch) * u ** 3) for u in steps]
        painter.blob(top + low[::-1], 1.5, BROWN)


def top_hat(painter, t, amount):
    painter.blob([(92, 12), (148, 12), (144, 56), (96, 56)], 3, (86, 92, 118))
    painter.stroke([(95, 49), (145, 49)], 9, RED)
    painter.stroke([(70, 61), (170, 61)], 9, (86, 92, 118))


def bow(painter, t, amount):
    flap = 1.5 * math.sin(t * 4)
    x, y = 172, 50
    for side in (-1, 1):
        painter.blob([(x, y), (x + side * 25, y - 15 - flap), (x + side * 25, y + 14 + flap)], 4, PINK)
    painter.circle(x, y, 7.5, LIGHT_PINK)


def lashes(painter, t, amount):
    for (x, y), side in zip(painter.eyes, (-1, 1)):
        for i in range(3):
            angle = -math.pi / 2 + side * (0.62 + i * 0.36)
            painter.stroke([(x + 32 * math.cos(angle), y + 32 * math.sin(angle)),
                            (x + 46 * math.cos(angle), y + 46 * math.sin(angle))], 4.5 * amount, WHITE)


def cat(painter, t, amount):
    twitch = 4 * max(0.0, math.sin(t * 2.3)) ** 6
    for side in (-1, 1):
        x = 120 + side * 62
        lift = twitch if side > 0 else 0
        painter.blob([(x - 23, 64), (x + 23, 64), (x + side * 13, 20 + lift)], 5, ORANGE)
        painter.blob([(x - 11, 60), (x + 11, 60), (x + side * 8, 34 + lift)], 3, LIGHT_PINK)
        for i in (-1, 0, 1):
            y = 168 + i * 9
            painter.stroke([(120 + side * 62, y), (120 + side * 96, y + i * 5 + 1.5 * math.sin(t * 5 + i))],
                           2.8, WHITE)
    painter.blob([(114, 160), (126, 160), (120, 167)], 2, PINK)


def dog(painter, t, amount):
    for side in (-1, 1):
        swing = 0.12 * math.sin(t * 5 + side)
        painter.ellipse(120 + side * 98, 94, 17, 40, BROWN, -side * (0.3 + swing))
    painter.ellipse(120, 160, 12, 8.5, BROWN)
    painter.ellipse(117, 157, 3.4, 2.2, WHITE)


def bunny(painter, t, amount):
    for side in (-1, 1):
        bend = 0.1 * math.sin(t * 2.6 + side) + (0.3 * max(0, math.sin(t * 1.3)) ** 8 if side > 0 else 0)
        x = 120 + side * 36
        painter.ellipse(x + 20 * math.sin(side * 0.12 + bend), 36, 15, 38, WHITE, side * 0.14 + bend)
        painter.ellipse(x + 20 * math.sin(side * 0.12 + bend), 38, 7, 27, LIGHT_PINK, side * 0.14 + bend)
    painter.blob([(115, 160), (125, 160), (120, 166)], 2, PINK)


def bunny_teeth(painter, t, amount):
    x, y = painter.mouth
    painter.blob([(x - 7, y + 5), (x - 1.8, y + 5), (x - 1.8, y + 13), (x - 7, y + 13)], 1.2, WHITE)
    painter.blob([(x + 1.8, y + 5), (x + 7, y + 5), (x + 7, y + 13), (x + 1.8, y + 13)], 1.2, WHITE)


def bear(painter, t, amount):
    for side in (-1, 1):
        painter.circle(120 + side * 76, 46 + math.sin(t * 3 + side), 23, BROWN)
        painter.circle(120 + side * 76, 47 + math.sin(t * 3 + side), 12.5, (226, 178, 128))
    painter.ellipse(120, 160, 11, 7.5, BROWN)


def frog(painter, t, amount):
    for x, y in painter.eyes:
        painter.stroke(_arc(x, y, 43, 0, math.tau, 36), 9, GREEN, True)


def chick(painter, t, amount):
    for i, dx in enumerate((-9, 0, 9)):
        painter.stroke([(120, 62), (120 + dx * 1.7 + 2 * math.sin(t * 5 + i), 36 - 6 * (i == 1))], 8, YELLOW)
    x, y = painter.mouth
    gap = 5 * abs(math.sin(t * 5)) ** 3
    painter.blob([(x - 13, y - 5), (x + 13, y - 5), (x, y - 14)], 3, ORANGE)
    painter.blob([(x - 11, y + gap), (x + 11, y + gap), (x, y + 8 + gap)], 3, (228, 116, 34))


def antennas(painter, t, amount):
    for side in (-1, 1):
        x = 120 + side * (44 + 3 * math.sin(t * 3))
        painter.stroke([(120 + side * 28, 66), (x, 28)], 5, GREEN)
        glow = 0.6 + 0.4 * math.sin(t * 6 + side)
        painter.circle(x, 24, 8.5, fade(GREEN, glow))


def fangs(painter, t, amount):
    x, y = painter.mouth
    for side in (-1, 1):
        cx = x + side * 10
        painter.blob([(cx - 4, y + 1), (cx + 4, y + 1), (cx, y + 14)], 1.2, WHITE)


def teeth(painter, t, amount):
    x, y = painter.mouth
    painter.stroke([(x - 18 * amount, y + 3), (x + 18 * amount, y + 3)], 1.8, BLACK)
    for i in range(-2, 3):
        painter.stroke([(x + i * 7 * amount, y - 5), (x + i * 7 * amount, y + 11)], 1.6 * amount, BLACK)


def tongue(painter, t, amount):
    x, y = painter.mouth
    length = (13 + 2.5 * math.sin(t * 7)) * amount
    painter.stroke([(x + 3, y + 5), (x + 3 + 1.5 * math.sin(t * 7), y + 5 + length)], 13 * amount, PINK)
    painter.stroke([(x + 3, y + 7), (x + 3, y + 2 + length)], 1.8 * amount, (190, 46, 92))


def bandage(painter, t, amount):
    x, y = 184, 62
    for dx, dy in ((14, 10), (-14, 10)):
        painter.stroke([(x - dx, y - dy), (x + dx, y + dy)], 13 * amount, (240, 196, 152))
    painter.circle(x, y, 5 * amount, (214, 158, 112))


def mask(painter, t, amount):
    x, y = painter.mouth
    puff = 2 * math.sin(t * 2)
    color = fade((150, 206, 240), amount)
    for side in (-1, 1):
        painter.stroke([(x + side * 36, y - 14), (x + side * 90, y - 40)], 3.4 * amount, fade(WHITE, amount))
    painter.blob([(x - 38, y - 17), (x + 38, y - 17), (x + 33, y + 15 + puff), (x, y + 24 + puff),
                  (x - 33, y + 15 + puff)], 6, color)
    for dy in (-6, 6):
        painter.stroke([(x - 28, y + dy), (x + 28, y + dy)], 2, fade((104, 162, 204), amount))


def thermometer(painter, t, amount):
    x, y = painter.mouth
    painter.stroke([(x + 4, y), (x + 42, y - 24)], 9 * amount, WHITE)
    fill = 0.55 + 0.35 * math.sin(t * 1.6)
    painter.stroke([(x + 8, y - 2), (x + 8 + 30 * fill, y - 2 - 19 * fill)], 3.6 * amount, RED)


# --- Đồ ăn, đồ vật ---------------------------------------------------------

def cookie(painter, t, amount):
    # Bị cắn dần rồi thay bánh mới
    life = _life(t, 3.2, 0.0)
    x, y = painter.mouth[0], painter.mouth[1] + 28 + 34 * (1 - amount) + 2 * math.sin(t * 12)
    painter.circle(x, y, 19, (214, 158, 92))
    for dx, dy in ((-8, -4), (6, -8), (2, 6), (-6, 9), (10, 4)):
        painter.circle(x + dx, y + dy, 2.8, (104, 62, 36))
    for i in range(int(life * 5)):
        painter.circle(x - 16 + i * 9, y - 17 + 3 * (i % 2), 8.5, BLACK)
    for i in range(4):
        crumb = _life(t, 0.6, i * 0.25)
        painter.circle(x + (i - 1.5) * 15 * (0.6 + crumb), y + 40 * crumb * crumb, 2.2 * (1 - crumb),
                       (214, 158, 92))


def food_dream(painter, t, amount):
    x, y = 188, 40 + 3 * math.sin(t * 2)
    for bx, by, r in ((150, 82, 3.5), (160, 70, 5.5)):
        painter.circle(bx, by, r * amount, WHITE)
    painter.ellipse(x, y, 40 * amount, 27 * amount, WHITE)
    painter.stroke([(x + 13 * amount, y - 9 * amount), (x + 21 * amount, y - 15 * amount)], 6 * amount, GRAY)
    painter.ellipse(x - 3, y + 1, 18 * amount, 12 * amount, BROWN, -0.5)


def drool(painter, t, amount):
    x, y = painter.mouth
    length = (16 + 9 * math.sin(t * 2.4)) * amount
    painter.stroke([(x + 9, y + 6), (x + 9, y + 8 + length)], 6 * amount, WATER)
    painter.circle(x + 9, y + 10 + length, 4.8 * amount, WATER)


def drink(painter, t, amount):
    x, y = painter.mouth[0] + 4, 212 + 44 * (1 - amount)
    painter.blob([(x - 15, y - 9), (x + 15, y - 9), (x + 11, y + 26), (x - 11, y + 26)], 3, (222, 240, 255))
    level = 4 + 5 * math.sin(t * 1.4)
    painter.blob([(x - 13, y + level), (x + 13, y + level), (x + 10, y + 25), (x - 10, y + 25)], 1.5, ORANGE)
    painter.stroke([(x + 3, y + 16), (x, y - 22), (x - 4, y - 30)], 4.4, RED)


def sun_and_fan(painter, t, amount):
    sun(painter, t, amount)
    for i in range(3):
        life = _life(t, 1.6, i / 3)
        painter.stroke([(24 + i * 15 + 3 * math.sin(k * 1.3 + t * 3), 226 - 30 * life - k * 4)
                        for k in range(5)], 3 * amount, fade(ORANGE, amount * _bell(life)))


def flames(painter, t, amount):
    for i in range(13):
        x = 6 + i * 19
        flick = 0.75 + 0.25 * math.sin(t * 11 + i * 2.1) + 0.12 * math.sin(t * 17 + i)
        height = (30 + 15 * (i % 2)) * flick * amount
        for size, color in ((1.0, RED), (0.68, ORANGE), (0.36, YELLOW)):
            painter.blob([(x - 10 * size, 246), (x + 10 * size, 246),
                          (x + 4 * math.sin(t * 8 + i), 244 - height * 1.5 * size)], 3, color)


def symbols(painter, t, amount):
    for i, (mark, x, y) in enumerate((("#", 36, 38), ("@", 72, 26), ("!", 104, 32), ("%", 138, 24), ("&", 174, 32),
                                      ("*", 206, 44))):
        pop = 0.75 + 0.35 * math.sin(t * 8 + i * 1.7)
        painter.text(x, y + 3 * math.sin(t * 9 + i), mark, 19 * amount * pop, fade(RED if i % 2 else YELLOW, amount))


def clock(painter, t, amount):
    x, y, r = 204, 40, 24 * amount
    painter.circle(x, y, r, WHITE)
    painter.circle(x, y, r * 0.82, DARK)
    for angle, reach, width in ((t * 5, 0.62, 3), (t * 0.42, 0.42, 4)):
        painter.stroke([(x, y), (x + r * reach * math.sin(angle), y - r * reach * math.cos(angle))], width, WHITE)
    painter.circle(x, y, 2.6, RED)


def broken_heart(painter, t, amount):
    x, y = 120, 36
    gap = 5 + 2.5 * math.sin(t * 2.4)
    crack = [(0, -0.7), (0.22, -0.3), (-0.16, 0.0), (0.2, 0.35), (0, 0.95)]
    size = 23 * amount
    for side in (-1, 1):
        half = [(px, py) for px, py in HEART if px * side > 0.02]
        half.sort(key=lambda q: math.atan2(q[1], q[0] * side))
        outline = [(x + side * gap + px * size, y + py * size) for px, py in half]
        seam = [(x + side * gap + px * size, y + py * size) for px, py in crack]
        painter.blob(outline + seam[::-1], 1.2, fade(PINK, amount))


def flying_kiss(painter, t, amount):
    life = _life(t, 1.7, 0.0)
    x, y = painter.mouth
    _heart(painter, x + 88 * life, y - 96 * life - 14 * math.sin(math.pi * life), (6 + 17 * life) * amount * _bell(life),
           fade(PINK, amount), 0.3 * math.sin(t * 5))


def rose(painter, t, amount):
    x, y = painter.mouth
    painter.stroke([(x - 28, y + 2), (x + 30, y - 2)], 4.4 * amount, GREEN)
    painter.ellipse(x + 10, y + 5, 8 * amount, 3.6 * amount, GREEN, 0.5)
    for dx, dy in ((0, -8), (8, -2), (5, 7), (-5, 7), (-8, -2)):
        painter.circle(x + 39 + dx * amount, y - 3 + dy * amount, 8 * amount, RED)
    painter.circle(x + 39, y - 3, 5.5 * amount, (255, 128, 116))


def stroking_hand(painter, t, amount):
    # Bàn tay nhìn từ trên, vuốt qua lại trên đầu
    x, y = 120 + 38 * math.sin(t * 3.4), 26 - 60 * (1 - amount) + 4 * abs(math.cos(t * 3.4))
    lean = 0.3 * math.cos(t * 3.4)
    skin, line = (255, 214, 178), (222, 160, 122)
    painter.stroke([(x + 14 * lean, y - 44), (x, y - 6)], 30, WATER)
    painter.ellipse(x, y, 25, 17, skin)
    for i in range(4):
        fx = x - 18 + i * 12
        painter.stroke([(fx, y + 4), (fx - 16 * lean, y + 25 - 3 * abs(i - 1.5))], 11.5, skin)
    for i in range(3):
        fx = x - 12 + i * 12
        painter.stroke([(fx, y + 9), (fx - 9 * lean, y + 19)], 1.6, line)
    painter.stroke([(x + 21, y - 2), (x + 33, y + 9)], 11, skin)


def bulb(painter, t, amount):
    x, y = 120, 32 - 40 * (1 - amount)
    glow = 0.75 + 0.25 * math.sin(t * 6)
    for i in range(7):
        angle = math.pi + i * math.pi / 6
        painter.stroke([(x + 27 * math.cos(angle), y + 27 * math.sin(angle)),
                        (x + (32 + 4 * glow) * math.cos(angle), y + (32 + 4 * glow) * math.sin(angle))],
                       4, fade(YELLOW, glow))
    painter.circle(x, y, 18, fade(YELLOW, glow))
    painter.stroke([(x - 5, y + 19), (x + 5, y + 19)], 10, YELLOW)
    painter.stroke([(x - 5, y + 27), (x + 5, y + 27)], 5, GRAY)


def magnifier(painter, t, amount):
    x, y = painter.eyes[1]
    painter.stroke([(x + 31, y + 31), (x + 52, y + 54)], 12 * amount, BROWN)
    painter.stroke(_arc(x, y, 43, 0, math.tau, 40), 7 * amount, GRAY, True)


def spinner(painter, t, amount):
    for i in range(10):
        angle = i * math.tau / 10
        light = ((i / 10 - t * 1.1) % 1.0) ** 1.6
        painter.circle(120 + 18 * math.cos(angle), 38 + 18 * math.sin(angle), 3.8 * amount,
                       fade(WATER, amount * (0.15 + 0.85 * light)))


def numbers(painter, t, amount):
    marks = "7+3=x2%9-5/8"
    for i, mark in enumerate(marks):
        life = _life(t, 3.0, _scatter(i, 1))
        painter.text(18 + i * 18.5, 66 - 58 * life, mark, 15 * amount * _bell(life),
                     fade(GREEN if i % 2 else WATER, amount * _bell(life)))


def code_rain(painter, t, amount):
    for i in range(13):
        speed = 1.6 + _scatter(i, 1.4)
        for k in range(5):
            life = (t / speed + _scatter(i, 1, 2) - k * 0.075) % 1.0
            digit = "01"[int(_scatter(i * 7 + k + int(t * 5), 2, 5))]
            painter.text(10 + i * 18.4, -6 + 256 * life, digit, 12 * amount,
                         fade((80, 255, 120), amount * (1 - k * 0.2) * 0.75))


def book(painter, t, amount):
    y = 212 + 40 * (1 - amount)
    turn = _life(t, 2.6, 0.0)
    for side in (-1, 1):
        painter.blob([(120, y - 6), (120 + side * 52, y - 14), (120 + side * 52, y + 18), (120, y + 26)], 3,
                     WHITE if side < 0 else (226, 230, 240))
        for i in range(3):
            painter.stroke([(120 + side * 12, y + 1 + i * 7), (120 + side * 43, y - 5 + i * 7)], 2.2, GRAY)
    if turn < 0.35:
        reach = math.cos(math.pi * turn / 0.35)
        painter.blob([(120, y - 6), (120 + 50 * reach, y - 26), (120 + 50 * reach, y + 8), (120, y + 26)], 2,
                     (246, 248, 255))


def thought_cloud(painter, t, amount):
    for x, y, r in ((160, 78, 3.5), (171, 66, 5.5)):
        painter.circle(x, y, r * amount, WHITE)
    _cloud(painter, 196, 36 + 3 * math.sin(t * 1.5), 17 * amount, WHITE)
    _heart(painter, 197, 38 + 3 * math.sin(t * 1.5), 9 * amount * (1 + 0.12 * math.sin(t * 5)), PINK)


def explosion(painter, t, amount):
    life = _life(t, 1.5, 0.0)
    for i in range(12):
        angle = math.pi + i * math.pi / 11
        reach = 26 + 74 * (1 - (1 - life) ** 2)
        painter.circle(120 + reach * 1.1 * math.cos(angle), 62 + reach * 0.62 * math.sin(angle),
                       (4 + 7 * (i % 3 == 0)) * amount * (1 - life), fade(CONFETTI[i % 6], amount))
    for dx, dy, r in ((-18, 4, 13), (0, -6, 17), (18, 4, 13)):
        painter.circle(120 + dx, 38 + dy + 2 * math.sin(t * 6 + dx), r * amount, ORANGE)
    painter.circle(120, 40, 11 * amount, YELLOW)


def ghost(painter, t, amount):
    x, y = 200 + 7 * math.sin(t * 1.6), 58 + 9 * math.sin(t * 2.3)
    color = fade((214, 224, 255), amount * 0.9)
    skirt = [(x + 21 - i * 6, y + 25 + 4 * math.sin(i * math.pi / 2 + t * 6)) for i in range(8)]
    painter.blob(_arc(x, y, 20, -math.pi, 0) + skirt, 2, color)
    for dx in (-7, 7):
        painter.ellipse(x + dx, y - 2, 3.4, 5, BLACK)
    painter.ellipse(x, y + 9, 3, 4 + math.sin(t * 5), BLACK)


def speed_lines(painter, t, amount):
    for i in range(12):
        life = _life(t, 0.5, _scatter(i, 1))
        y = 14 + i * 19
        x = 262 - 300 * life
        painter.stroke([(x, y), (x + 30, y)], 3 * amount, fade(WATER, amount * 0.55 * _bell(life)))


def money(painter, t, amount):
    for i in range(9):
        life = _life(t, 2.6 + _scatter(i, 1, 3), _scatter(i, 1))
        x, y = _scatter(i, 220, 1) + 10, -14 + 268 * life
        turn = abs(math.cos(t * 3 + i))
        painter.ellipse(x, y, (2.5 + 9.5 * turn) * amount, 12 * amount, YELLOW)
        if turn > 0.45:
            painter.text(x, y, "$", 14 * amount, (150, 96, 10))


def battery(painter, t, amount, charging=False):
    x, y = 120, 36 - 40 * (1 - amount)
    level = _life(t, 2.4, 0.0) if charging else 0.12
    color = GREEN if charging else RED
    blink = 1 if charging else 0.55 + 0.45 * math.sin(t * 6)
    painter.blob([(x - 27, y - 12), (x + 27, y - 12), (x + 27, y + 12), (x - 27, y + 12)], 4.5, WHITE)
    painter.blob([(x - 26, y - 11), (x + 26, y - 11), (x + 26, y + 11), (x - 26, y + 11)], 1.5, BLACK)
    painter.stroke([(x + 35, y - 5), (x + 35, y + 5)], 5, WHITE)
    painter.blob([(x - 22, y - 7), (x - 21 + 43 * level, y - 7), (x - 21 + 43 * level, y + 7), (x - 22, y + 7)], 1.5,
                 fade(color, blink))


def low_power(painter, t, amount):
    battery(painter, t, amount)


def charge(painter, t, amount):
    battery(painter, t, amount, charging=True)
    painter.blob([(123, 24), (112, 38), (119, 38), (116, 49), (128, 34), (121, 34)], 1, YELLOW)


def gamepad(painter, t, amount):
    y = 214 + 42 * (1 - amount) + 1.5 * math.sin(t * 11)
    painter.blob([(82, y - 8), (158, y - 8), (170, y + 16), (150, y + 14), (136, y + 6), (104, y + 6), (90, y + 14),
                  (70, y + 16)], 7, PURPLE)
    painter.stroke([(90, y), (104, y)], 5, WHITE)
    painter.stroke([(97, y - 7), (97, y + 7)], 5, WHITE)
    for i, (dx, dy) in enumerate(((0, -6), (7, 0), (0, 6), (-7, 0))):
        pressed = int(t * 6) % 4 == i
        painter.circle(144 + dx, y + dy, 3.6, WHITE if pressed else CONFETTI[i])


def dumbbell(painter, t, amount):
    y = 210 - 22 * (0.5 - 0.5 * math.cos(t * 3.8)) + 44 * (1 - amount)
    painter.stroke([(60, y), (180, y)], 6, GRAY)
    for side in (-1, 1):
        painter.stroke([(120 + side * 56, y - 13), (120 + side * 56, y + 13)], 12, WATER)
        painter.stroke([(120 + side * 71, y - 9), (120 + side * 71, y + 9)], 9, WATER)


def camera_flash(painter, t, amount):
    y = 208 + 44 * (1 - amount)
    life = _life(t, 1.9, 0.0)
    painter.blob([(88, y - 9), (152, y - 9), (152, y + 23), (88, y + 23)], 6, GRAY)
    painter.blob([(107, y - 18), (133, y - 18), (133, y - 9), (107, y - 9)], 3, GRAY)
    painter.circle(120, y + 7, 14, DARK)
    painter.circle(120, y + 7, 8, WATER)
    if life < 0.16:
        flash = 1 - life / 0.16
        for i in range(10):
            angle = i * math.tau / 10
            painter.stroke([(145 + 7 * math.cos(angle), y - 6 + 7 * math.sin(angle)),
                            (145 + 34 * flash * math.cos(angle), y - 6 + 34 * flash * math.sin(angle))], 4,
                           fade(WHITE, flash))


def ball(painter, t, amount):
    bounce = abs(math.sin(t * 3.4))
    x, y = 120 + 74 * math.sin(t * 1.7), 222 - 176 * bounce * amount
    spin = t * 5
    painter.circle(x, y, 17 * amount, WHITE)
    painter.circle(x, y, 5.6 * amount, DARK)
    for i in range(5):
        angle = spin + i * math.tau / 5
        painter.circle(x + 13 * math.cos(angle), y + 13 * math.sin(angle), 3.6 * amount, DARK)


def microphone(painter, t, amount):
    x, y = painter.mouth[0] + 26, painter.mouth[1] + 18 + 50 * (1 - amount)
    painter.stroke([(x, y), (x + 20, y + 36)], 9, GRAY)
    painter.circle(x - 3, y - 4, 13, (210, 216, 228))
    for i in (-1, 0, 1):
        painter.stroke([(x - 12, y - 4 + i * 6), (x + 6, y - 4 + i * 6)], 1.6, DARK)


def static_noise(painter, t, amount):
    frame = int(t * 16)
    for i in range(9):
        if _scatter(i + frame * 3, 1, 1) < 0.55:
            y = _scatter(i + frame * 5, 236, 2)
            x = _scatter(i + frame * 7, 170, 3)
            width = 20 + _scatter(i + frame, 70, 4)
            painter.stroke([(x, y), (x + width, y)], 2 + _scatter(i + frame, 6, 6),
                           fade((WATER, PINK, WHITE, GREEN)[i % 4], amount * 0.85))


def umbrella(painter, t, amount):
    y = 58 - 80 * (1 - amount) + 2 * math.sin(t * 2)
    painter.blob(_arc(120, y, 84, -math.pi, 0, 24, 0.55), 2, RED)
    for x in (64, 92, 120, 148, 176):
        painter.circle(x, y + 3, 13, BLACK)
    painter.stroke([(120, y - 48), (120, y - 54)], 5, WHITE)


def butterfly_visitor(painter, t, amount):
    x = 120 + 84 * math.sin(t * 0.9)
    y = 46 + 24 * math.sin(t * 2.1)
    flap = 0.25 + 0.75 * abs(math.sin(t * 9))
    for side in (-1, 1):
        painter.ellipse(x + side * 9 * flap, y - 5, 10 * flap * amount, 11 * amount, PURPLE, side * 0.5)
        painter.ellipse(x + side * 7 * flap, y + 7, 7 * flap * amount, 8 * amount, PINK, -side * 0.4)
    painter.stroke([(x, y - 8), (x, y + 10)], 3.6 * amount, WHITE)


def sneeze_spray(painter, t, amount):
    life = _life(t, 2.6, 0.0) * 2.6
    x, y = painter.mouth
    if 1.35 < life < 2.1:
        burst = (life - 1.35) / 0.75
        for i in range(14):
            angle = math.pi * (0.12 + 0.76 * i / 13)
            reach = 72 * (1 - (1 - burst) ** 2)
            painter.circle(x + reach * math.cos(angle), y + reach * 0.75 * math.sin(angle), 3.8 * (1 - burst) * amount,
                           fade(WATER, amount))


def green_goo(painter, t, amount):
    for i in range(5):
        life = _life(t, 2.2, i / 5)
        painter.stroke(_arc(48 + 36 * i, 36 - 24 * life, 6 + 5 * life, t * 2 + i, t * 2 + i + 5), 3 * amount,
                       fade(GREEN, amount * _bell(life)))


def tear_beads(painter, t, amount):
    for (x, y), side in zip(painter.eyes, (-1, 1)):
        tremble = 1.2 * math.sin(t * 7 + side)
        painter.circle(x + side * 15, y + 23 + tremble, 7.5 * amount, WATER)
        painter.circle(x + side * 13, y + 20 + tremble, 2.2 * amount, WHITE)


def dust(painter, t, amount):
    life = _life(t, 1.6, 0.0)
    for side in (-1, 1):
        for i in range(2):
            painter.circle(painter.mouth[0] + side * (22 + 46 * life + i * 9), painter.mouth[1] + 4 + 5 * i,
                           (4 + 7 * life) * amount, fade(GRAY, amount * 0.7 * (1 - life)))


def incense(painter, t, amount):
    for i in range(5):
        radius = 36 + 17 * i
        pulse = 0.5 + 0.5 * math.sin(t * 1.6 - i * 0.8)
        painter.stroke(_arc(120, 126, radius + 60, -math.pi * 0.86, -math.pi * 0.14, 30), 2.6 * amount,
                       fade(PURPLE, amount * pulse * 0.7))


ATTACHED = {f.__name__: f for f in (
    crown, halo, wings, horns, party_hat, santa_hat, nightcap, wizard_hat, chef_hat, grad_cap, pirate_hat,
    ninja_band, headphones, top_hat, bow, cat, dog, bunny, bear, antennas, bandage,
)}
BEHIND = {f.__name__: f for f in (
    hearts, tears, notes, sparkles, steam, rain, drizzle, snow, petals, sun, rays, night, confetti, fireworks, balloons,
    code_rain, money, speed_lines, incense, sun_and_fan, numbers,
)}
IN_FRONT = {f.__name__: f for f in (
    joy, sweat, blush, exclaim, question, dots, vein, zzz, orbit, glasses, listening, lightning, soap_bubbles, cake,
    trophy, devil_tail, eye_patch, round_glasses, monocle, mustache, lashes, frog, fangs, teeth, tongue, mask,
    thermometer, cookie, food_dream, drool, drink, flames, symbols, clock, broken_heart, flying_kiss, rose,
    stroking_hand, bulb, magnifier, spinner, book, thought_cloud, explosion, ghost, low_power, charge, gamepad,
    dumbbell, camera_flash, ball, microphone, static_noise, umbrella, butterfly_visitor, sneeze_spray, green_goo,
    tear_beads, dust, chick, bunny_teeth,
)}
PROPS = {**BEHIND, **ATTACHED, **IN_FRONT}
