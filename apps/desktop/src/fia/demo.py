"""Xem thử các cảm xúc. Không cần API key, micro hay camera.

Chạy: python -m fia.demo
"""
import time

import pygame

from fia.emotion import Activity, Emotion
from fia.presentation.face import Face
from fia.presentation.window import RobotWindow

WINDOW_SIZE = 480
RESOLUTION = 480
AUTO_SECONDS = 3.0
HELP = "Trái/Phải: đổi   Space: tự chạy   L: nghe   T: nghĩ   S: nói   Esc: thoát"
ACTIVITY_KEYS = {
    pygame.K_l: Activity.LISTENING,
    pygame.K_t: Activity.THINKING,
    pygame.K_s: Activity.SPEAKING,
}


def main():
    pygame.init()
    window = RobotWindow("Fia demo", (WINDOW_SIZE,) * 2, (RESOLUTION,) * 2)
    face = Face(RESOLUTION, time.monotonic())
    clock = pygame.time.Clock()
    index, auto, activity = 0, True, Activity.NONE
    changed = time.monotonic()
    print(HELP)
    print(f"Cảm xúc: {Emotion.ALL[index]}")

    while True:
        now = time.monotonic()
        step = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    step, auto = (1 if event.key == pygame.K_RIGHT else -1), False
                elif event.key == pygame.K_SPACE:
                    auto, changed = not auto, now
                elif event.key in ACTIVITY_KEYS:
                    chosen = ACTIVITY_KEYS[event.key]
                    activity = Activity.NONE if activity == chosen else chosen
            window.handle(event)
        if auto and now - changed > AUTO_SECONDS:
            step = 1
        if step:
            index, changed = (index + step) % len(Emotion.ALL), now
            print(f"Cảm xúc: {Emotion.ALL[index]}")
        face.draw(window.canvas, now, Emotion.ALL[index], activity)
        window.present()
        clock.tick(60)


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
