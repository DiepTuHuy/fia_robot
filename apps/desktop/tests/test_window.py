import pygame

from fia.presentation.window import RobotWindow


def test_draw_and_drag():
    pygame.init()
    window = RobotWindow("Fia", (240, 240), (480, 480))
    window.canvas.fill((255, 255, 255))
    window.present()
    pygame.event.get()

    x, y = window.position
    window.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 100)))
    window.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(120, 130)))
    window.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(120, 130)))
    assert window.position == (x + 20, y + 30)
    window.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(0, 0)))
    assert window.position == (x + 20, y + 30)
