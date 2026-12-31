"""Cửa sổ không viền, luôn nằm trên cùng, kéo được bằng chuột.

Dùng API cửa sổ của SDL2 có sẵn trong pygame, nên Windows và macOS chạy
chung một mã.
"""
import os

import pygame
from pygame._sdl2.video import Renderer, Texture, Window

MAX_RESOLUTION = 960


class RobotWindow:
    def __init__(self, title, size):
        """size: cạnh cửa sổ, theo đơn vị của hệ điều hành."""
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "linear")
        self._window = Window(
            title, (size, size), borderless=True, always_on_top=True, allow_highdpi=True
        )
        self._renderer = Renderer(self._window)
        self._size = size
        # Số pixel thật: màn hình Retina có gấp đôi kích thước cửa sổ
        self.resolution = min(MAX_RESOLUTION, self._renderer.get_viewport().width)
        self._texture = Texture(self._renderer, (self.resolution,) * 2, depth=32, streaming=True)
        self._grab = None

    def pointer(self):
        """Vị trí chuột trong khung 240x240, None nếu chuột ở ngoài."""
        if not pygame.mouse.get_focused():
            return None
        return tuple(c * 240 / self._size for c in pygame.mouse.get_pos())

    @property
    def position(self):
        return tuple(self._window.position)

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._grab = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._grab = None
        elif event.type == pygame.MOUSEMOTION and self._grab:
            x, y = self._window.position
            self._window.position = (
                x + event.pos[0] - self._grab[0],
                y + event.pos[1] - self._grab[1],
            )

    def present(self, image):
        self._texture.update(image)
        self._renderer.clear()
        self._renderer.blit(self._texture)
        self._renderer.present()
