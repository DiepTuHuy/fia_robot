import pygame

from fia.presentation.painter import Painter
from fia.presentation.window import RobotWindow


def test_draw_and_drag():
    pygame.init()
    window = RobotWindow("Fia", 240)
    assert window.resolution >= 240
    window.present(Painter(window.resolution).surface)
    pygame.event.get()

    x, y = window.position
    window.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 100)))
    window.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(120, 130)))
    window.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(120, 130)))
    assert window.position == (x + 20, y + 30)
    window.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(0, 0)))
    assert window.position == (x + 20, y + 30)
