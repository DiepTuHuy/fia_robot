"""Vòng lặp chính: nhận phím và chuột, cập nhật cảm xúc, vẽ khuôn mặt."""
import time

import pygame


class App:
    def __init__(self, window, face, touch, mood, conversation, tts, music, camera, sounds, vocalizer, fps):
        self._window = window
        self._face = face
        self._touch = touch
        self._mood = mood
        self._conversation = conversation
        self._tts = tts
        self._music = music
        self._camera = camera
        self._sounds = sounds
        self._vocalizer = vocalizer
        self._fps = fps

    def run(self):
        clock = pygame.time.Clock()
        while self._handle_events():
            self._update(time.monotonic())
            clock.tick(self._fps)

    def _handle_events(self):
        now = time.monotonic()
        last_motion = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self._conversation.start()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                self._sounds.toggle_mute()
            elif event.type == pygame.MOUSEMOTION:
                # Tọa độ tính theo cửa sổ, nên mỗi khung hình chỉ dời một lần
                last_motion = event
            else:
                self._handle_mouse(event, now)
        if last_motion:
            self._handle_mouse(last_motion, now)
        return True

    def _handle_mouse(self, event, now):
        self._window.handle(event)
        kind = self._touch.handle(event, self._window.position[0], now)
        if kind:
            self._mood.touch(kind, now)
            if not self._occupied():
                self._sounds.touch(kind)

    def _occupied(self):
        """Đang nghe, đang nói hoặc có nhạc: Fia không kêu để khỏi lẫn vào micro và giọng đọc."""
        return self._conversation.busy or self._tts.is_speaking() or self._music.is_playing()

    def _update(self, now):
        self._conversation.update()
        self._mood.update(
            now,
            face_detected=self._camera.face_detected,
            busy=self._conversation.busy,
            speaking=self._tts.is_speaking(),
            music=self._music.is_playing(),
        )
        self._window.present(self._face.draw(
            now, self._mood.emotion, self._conversation.activity, self._window.pointer()))
        self._vocalizer.update(now, self._face.clock, self._mood.emotion, allowed=not self._occupied())
