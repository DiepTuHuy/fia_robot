"""Xem thử và chơi với Fia. Không cần API key, micro hay camera.

Chạy: python -m fia.demo           xem lần lượt các cảm xúc
      python -m fia.demo --pet     nuôi Fia: tự sinh hoạt, biết được vuốt ve
"""
import sys
import time

import pygame

from fia.application.mood import Mood
from fia.emotion import LABELS, Activity, Emotion
from fia.presentation.face import Face
from fia.presentation.touch import TouchDetector
from fia.presentation.window import RobotWindow

WINDOW_SIZE = 480
AUTO_SECONDS = 5.0
HELP = """Trái/Phải: đổi cảm xúc   Lên/Xuống: nhảy 10 cái   Space: tự chạy
P: nuôi Fia (rê chuột qua lại để vuốt, bấm để chọc, kéo lắc cửa sổ)
L: nghe   T: nghĩ   S: nói   Esc: thoát"""
STEPS = {pygame.K_LEFT: -1, pygame.K_RIGHT: 1, pygame.K_UP: 10, pygame.K_DOWN: -10}
ACTIVITY_KEYS = {
    pygame.K_l: Activity.LISTENING,
    pygame.K_t: Activity.THINKING,
    pygame.K_s: Activity.SPEAKING,
}


def main():
    pygame.init()
    window = RobotWindow("Fia demo", WINDOW_SIZE)
    face = Face(window.resolution, time.monotonic())
    touch, mood = TouchDetector(WINDOW_SIZE), Mood()
    clock = pygame.time.Clock()
    index, auto, pet, activity = 0, True, "--pet" in sys.argv[1:], Activity.NONE
    changed, shown = time.monotonic(), None
    print(HELP)

    while True:
        now = time.monotonic()
        step = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key in STEPS:
                    step, auto, pet = STEPS[event.key], False, False
                elif event.key == pygame.K_SPACE:
                    auto, pet, changed = pet or not auto, False, now
                elif event.key == pygame.K_p:
                    pet = not pet
                    mood.reset()
                elif event.key in ACTIVITY_KEYS:
                    chosen = ACTIVITY_KEYS[event.key]
                    activity = Activity.NONE if activity == chosen else chosen
            window.handle(event)
            kind = touch.handle(event, window.position[0], now)
            if kind and pet:
                mood.touch(kind, now)
        if auto and not pet and now - changed > AUTO_SECONDS:
            step = 1
        if step:
            index, changed = (index + step) % len(Emotion.ALL), now
        if pet:
            mood.update(now, face_detected=False, busy=False, speaking=False)
        emotion = mood.emotion if pet else Emotion.ALL[index]
        if emotion != shown:
            shown = emotion
            number = "" if pet else f"{index + 1}/{len(Emotion.ALL)}  "
            print(f"{number}{emotion}: {LABELS[emotion]}", flush=True)
        window.present(face.draw(now, emotion, activity, window.pointer()))
        clock.tick(60)


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
