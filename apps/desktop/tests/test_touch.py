import pygame

from fia.emotion import Touch
from fia.presentation.touch import TouchDetector


def event(kind, x=0):
    return pygame.event.Event(kind, button=1, pos=(x, 100))


def test_stroke_needs_back_and_forth():
    touch = TouchDetector(240)
    one_way = [touch.handle(event(pygame.MOUSEMOTION, x), 0, x / 200) for x in range(0, 240, 5)]
    assert set(one_way) == {None}
    path = [*range(60, 180, 10), *range(180, 60, -10), *range(60, 180, 10), *range(180, 60, -10)]
    kinds = {touch.handle(event(pygame.MOUSEMOTION, x), 0, 5 + i / 60) for i, x in enumerate(path)}
    assert Touch.STROKE in kinds


def test_quick_click_is_a_poke_but_drag_is_not():
    touch = TouchDetector(240)
    touch.handle(event(pygame.MOUSEBUTTONDOWN), 500, 0.0)
    assert touch.handle(event(pygame.MOUSEBUTTONUP), 500, 0.1) == Touch.POKE
    touch.handle(event(pygame.MOUSEBUTTONDOWN), 500, 1.0)
    assert touch.handle(event(pygame.MOUSEBUTTONUP), 560, 1.1) is None


def test_shaking_the_window():
    touch = TouchDetector(240)
    touch.handle(event(pygame.MOUSEBUTTONDOWN, 100), 500, 0.0)
    kinds = [touch.handle(event(pygame.MOUSEMOTION, 100), 500 + 80 * (i % 2), i * 0.1) for i in range(10)]
    assert Touch.SHAKE in kinds
