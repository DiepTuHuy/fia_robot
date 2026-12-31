"""Các hình cơ bản, mỗi hình là một vòng điểm khép kín trong khung -1..1."""
import math

import numpy as np

HALF = 40              # số điểm ở nửa trên, nửa dưới
COUNT = HALF * 2
_SPREAD = -np.cos(np.linspace(0, math.pi, HALF))   # -1 đến 1, dày ở hai đầu


def _resample(points):
    """Chia lại vòng điểm thành COUNT điểm cách đều, bắt đầu từ điểm trái nhất phía trên."""
    points = np.asarray(points, dtype=float)
    closed = np.vstack([points, points[:1]])
    steps = np.hypot(*np.diff(closed, axis=0).T)
    along = np.concatenate([[0], np.cumsum(steps)])
    at = np.linspace(0, along[-1], COUNT, endpoint=False)
    return np.column_stack([np.interp(at, along, closed[:, i]) for i in (0, 1)])


def _heart():
    t = np.linspace(0, math.tau, 240, endpoint=False) - math.pi / 2
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    return _resample(np.column_stack([x / 16, (y + 2.5) / 14.5]))


def _star():
    corners = []
    for i in range(10):
        angle = -math.pi + i * math.pi / 5 + math.pi / 10
        radius = 1.0 if i % 2 == 0 else 0.52
        corners.append((radius * math.cos(angle), radius * math.sin(angle)))
    return _resample(corners)


HEART = _heart()
STAR = _star()


def place(shape, x, y, w, h, angle=0.0):
    c, s = math.cos(angle), math.sin(angle)
    px, py = shape[:, 0] * w, shape[:, 1] * h
    return np.column_stack([x + px * c - py * s, y + px * s + py * c])


def eye_outline(w, h, p, top, top_s, top_c, bot, bot_s, bot_c, side):
    """Viền mắt: hình tròn hoặc vuông tròn bị mí trên và mí dưới che bớt.

    side là 1 cho mắt trái, -1 cho mắt phải (phía mũi nằm bên nào).
    """
    p = max(1.2, p)

    def edges(u):
        arch = (1 - np.minimum(np.abs(u), 1.0) ** p) ** (1 / p)
        nose = u * side
        upper = np.maximum(-arch, -1 + 2 * top + top_s * nose + top_c * arch)
        lower = np.minimum(arch, 1 - 2 * bot + bot_s * nose - bot_c * arch)
        return upper, lower

    # Chỉ giữ phần mà hai mí chưa chạm nhau
    grid = np.linspace(-1, 1, 161)
    upper, lower = edges(grid)
    visible = np.flatnonzero(lower - upper > 0.01)
    u0, u1 = (grid[visible[0]], grid[visible[-1]]) if len(visible) else (-1.0, 1.0)
    u = (u0 + u1) / 2 + (u1 - u0) / 2 * _SPREAD
    upper, lower = edges(u)
    middle = (upper + lower) / 2
    upper, lower = np.minimum(upper, middle), np.maximum(lower, middle)
    x = np.concatenate([u, u[::-1]]) * w
    y = np.concatenate([upper, lower[::-1]]) * h
    return np.column_stack([x, y])
