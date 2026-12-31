"""Vòng lặp chính: nhận phím và chuột, cập nhật cảm xúc, vẽ mắt."""
import time

import pygame


class App:
    def __init__(self, window, eyes, mood, conversation, tts, camera, fps):
        self._window = window
        self._eyes = eyes
        self._mood = mood
        self._conversation = conversation
        self._tts = tts
        self._camera = camera
        self._fps = fps

    def run(self):
        clock = pygame.time.Clock()
        while self._handle_events():
            self._update(time.monotonic())
            clock.tick(self._fps)

    def _handle_events(self):
        last_motion = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self._conversation.start()
            elif event.type == pygame.MOUSEMOTION:
                # Tọa độ tính theo cửa sổ, nên mỗi khung hình chỉ dời một lần
                last_motion = event
            else:
                self._window.handle(event)
        if last_motion:
            self._window.handle(last_motion)
        return True

    def _update(self, now):
        self._conversation.update()
        self._mood.update(
            now,
            face_detected=self._camera.face_detected,
            busy=self._conversation.busy,
            speaking=self._tts.is_speaking(),
        )
        self._eyes.draw(self._window.canvas, now, self._mood.emotion, self._conversation.activity)
        self._window.present()
