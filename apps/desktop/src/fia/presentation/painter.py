"""Vẽ hình bo tròn, khử răng cưa. Mọi tọa độ theo khung 240x240, gốc ở góc trên trái."""
import math

import numpy as np
import pygame

UNITS = 240
SUPERSAMPLE = 2


class Painter:
    def __init__(self, size):
        """size: cạnh ảnh đầu ra, tính bằng pixel."""
        self._big = pygame.Surface((size * SUPERSAMPLE,) * 2, depth=32)
        self._small = pygame.Surface((size, size), depth=32)
        self._scale = size * SUPERSAMPLE / UNITS

    def clear(self):
        self._big.fill((0, 0, 0))

    def finish(self, target):
        pygame.transform.smoothscale(self._big, self._small.get_size(), self._small)
        # Quầng sáng nhẹ quanh mắt như màn hình thật
        glow = pygame.transform.smoothscale(self._small, (30, 30))
        glow.fill((46, 46, 46), special_flags=pygame.BLEND_MULT)
        glow = pygame.transform.smoothscale(glow, self._small.get_size())
        self._small.blit(glow, (0, 0), special_flags=pygame.BLEND_ADD)
        if target.get_size() == self._small.get_size():
            target.blit(self._small, (0, 0))
        else:
            pygame.transform.smoothscale(self._small, target.get_size(), target)

    def circle(self, x, y, radius, color):
        if radius > 0.05:
            s = self._scale
            pygame.draw.circle(self._big, color, (x * s, y * s), radius * s)

    def blob(self, points, radius, color):
        """Đa giác kín, nở ra radius nên mọi góc đều tròn."""
        s = self._scale
        scaled = np.asarray(points) * s
        pygame.draw.polygon(self._big, color, scaled)
        self._outline(scaled, radius * s, color, closed=True)

    def stroke(self, points, width, color):
        """Nét vẽ đầu tròn."""
        if width > 0.05:
            s = self._scale
            self._outline(np.asarray(points) * s, width * s / 2, color, closed=False)

    def _outline(self, points, radius, color, closed):
        if radius < 0.5:
            return
        previous = points[-1] if closed else None
        for point in points:
            pygame.draw.circle(self._big, color, point, radius)
            if previous is not None:
                dx, dy = point - previous
                length = math.hypot(dx, dy)
                if length > radius * 0.6:  # Gần nhau thì hai hình tròn đã đủ khít
                    nx, ny = -dy / length * radius, dx / length * radius
                    pygame.draw.polygon(self._big, color, (
                        (previous[0] + nx, previous[1] + ny), (point[0] + nx, point[1] + ny),
                        (point[0] - nx, point[1] - ny), (previous[0] - nx, previous[1] - ny),
                    ))
            previous = point


def fade(color, amount):
    """Mờ dần về nền đen."""
    amount = max(0.0, min(1.0, amount))
    return tuple(int(c * amount) for c in color)
