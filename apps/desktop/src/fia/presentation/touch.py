"""Nhận ra chủ đang vuốt ve, chọc hay lắc Fia, từ sự kiện chuột."""
import math

import pygame

from fia.emotion import Touch

STROKE_TURNS = 2            # Đổi hướng ngang mấy lần thì tính là vuốt ve
STROKE_MIN_SWING = 0.12     # so với cạnh cửa sổ
STROKE_WINDOW = 1.6         # giây
POKE_MAX_SECONDS = 0.35
POKE_MAX_MOVE = 6           # pixel
SHAKE_TURNS = 4


class _Swings:
    """Đếm số lần đổi hướng ngang gần đây."""

    def __init__(self, min_swing):
        self._min = min_swing
        self._extreme = None
        self._direction = 0
        self._turns = []

    def add(self, x, now):
        if self._extreme is None:
            self._extreme = x
        moved = x - self._extreme
        if moved * self._direction > 0:
            self._extreme = x
        elif abs(moved) >= self._min:
            if self._direction:
                self._turns.append(now)
            self._direction = math.copysign(1, moved)
            self._extreme = x
        self._turns = [t for t in self._turns if now - t < STROKE_WINDOW]
        return len(self._turns)

    def reset(self):
        self.__init__(self._min)


class TouchDetector:
    def __init__(self, size):
        self._stroke = _Swings(size * STROKE_MIN_SWING)
        self._shake = _Swings(size * STROKE_MIN_SWING)
        self._pressed_at = None
        self._pressed_x = 0

    def handle(self, event, window_x, now):
        """Trả về Touch.STROKE, POKE, SHAKE hoặc None. window_x: vị trí cửa sổ trên màn hình."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._pressed_at, self._pressed_x = now, window_x
            self._shake.reset()
            self._stroke.reset()
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._pressed_at is not None:
            quick = now - self._pressed_at < POKE_MAX_SECONDS
            still = abs(window_x - self._pressed_x) < POKE_MAX_MOVE
            self._pressed_at = None
            if quick and still:
                return Touch.POKE
        elif event.type == pygame.MOUSEMOTION:
            if self._pressed_at is not None:    # Đang kéo cửa sổ
                if self._shake.add(window_x + event.pos[0], now) >= SHAKE_TURNS:
                    return Touch.SHAKE
            elif self._stroke.add(event.pos[0], now) >= STROKE_TURNS:
                return Touch.STROKE
        return None
