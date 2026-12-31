"""Cửa sổ không viền, luôn nằm trên cùng, kéo được bằng chuột.

Dùng API cửa sổ của SDL2 có sẵn trong pygame, nên Windows và macOS chạy
chung một mã.
"""
import os

import pygame
from pygame._sdl2.video import Renderer, Texture, Window


class RobotWindow:
    def __init__(self, title, size, resolution):
        """size: kích thước cửa sổ. resolution: độ phân giải ảnh vẽ, cao hơn để nét trên Retina."""
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "linear")
        self._window = Window(
            title, size, borderless=True, always_on_top=True, allow_highdpi=True
        )
        self._renderer = Renderer(self._window)
        self.canvas = pygame.Surface(resolution, depth=32)
        self._texture = Texture(self._renderer, resolution, streaming=True)
        self._grab = None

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

    def present(self):
        self._texture.update(self.canvas)
        self._renderer.clear()
        self._renderer.blit(self._texture)
        self._renderer.present()
