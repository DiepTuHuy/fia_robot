"""Animation mắt: chọn khung hình theo cảm xúc, rồi thêm chuyển động theo hoạt động.

Mọi video intro bắt đầu và mọi video outro kết thúc ở mắt mở bình thường
(khung đầu của idle_loop). Outro chỉ khớp với khung đầu của loop, nên khi
đổi cảm xúc animator tua loop về khung đầu trước khi chạy outro.
"""
import math
import random
from pathlib import Path

import cv2
import numpy as np
import pygame

from fia.emotion import Activity, Emotion
from fia.log import log

VIDEO_FPS = 60
GLANCES = ("look_left", "look_right")
# Intro và outro của các bộ này bắt đầu từ mắt nhắm, cần nối thêm khung hình
STARTS_CLOSED = {Emotion.SAD}

BLINK_INTERVAL = (2.0, 5.0)
GLANCE_CHANCE = 0.3
DOUBLE_BLINK_CHANCE = 0.2
GRAY_PALETTE = [(i, i, i) for i in range(256)]


def load_video(path, size):
    """Đọc video thành các surface xám 8-bit (bằng 1/3 bộ nhớ so với RGB)."""
    capture = cv2.VideoCapture(str(path))
    frames = []
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, size, interpolation=cv2.INTER_AREA)
        surface = pygame.Surface(size, depth=8)
        surface.set_palette(GRAY_PALETTE)
        pixels = pygame.surfarray.pixels2d(surface)
        pixels[:] = np.transpose(gray)
        del pixels
        frames.append(surface)
    capture.release()
    if not frames:
        raise FileNotFoundError(f"Không đọc được video mắt: {path}")
    return frames


class EyeClips:
    """Các chuỗi khung hình đã ghép sẵn, lấy từ thư mục assets/eyes."""

    def __init__(self, directory, size):
        directory = Path(directory)

        def load(name):
            return load_video(directory / f"{name}.mp4", size)

        self.blink = load("idle_intro")
        self.double_blink = load("idle_loop")
        self.rest = self.double_blink[0]
        self.intro, self.loop, self.outro = {}, {}, {}
        for emotion in Emotion.ALL:
            if emotion == Emotion.IDLE:
                continue
            intro, outro = load(f"{emotion}_intro"), load(f"{emotion}_outro")
            if emotion in STARTS_CLOSED:
                intro, outro = outro[::-2] + intro, intro[::-3] + outro
            self.intro[emotion] = intro
            self.loop[emotion] = load(f"{emotion}_loop")
            self.outro[emotion] = outro
        self.glances = [
            load(f"{name}_intro") + load(f"{name}_loop") + load(f"{name}_outro")
            for name in GLANCES
        ]


class EyeAnimator:
    """Chọn khung hình theo thời gian thực, nên tốc độ không phụ thuộc FPS."""

    def __init__(self, clips, now, rng=random):
        self._clips = clips
        self._rng = rng
        self.current = Emotion.IDLE
        self._phase = "rest"
        self._frames = [clips.rest]
        self._started = now
        self._schedule_idle_action(now)

    def update(self, now, target):
        index = int((now - self._started) * VIDEO_FPS)

        if self._phase == "loop":
            index = self._ping_pong(index)
            if target != self.current:
                rewind = self._frames[index::-2]
                self._play("leave", rewind + self._clips.outro[self.current], now)
                index = 0
        elif self._phase == "intro" and target != self.current:
            index = min(index, len(self._frames) - 1)
            self._play("leave", self._frames[index::-2] + [self._clips.rest], now)
            index = 0
        elif self._phase != "rest" and index >= len(self._frames):
            self._finish(now)
            index = 0

        if self._phase == "rest":
            index = 0
            if target != Emotion.IDLE:
                self.current = target
                self._play("intro", self._clips.intro[target], now)
            elif now >= self._next_idle_action:
                self._play("idle_action", self._pick_idle_action(), now)

        return self._frames[index]

    def _play(self, phase, frames, now):
        self._phase = phase
        self._frames = frames
        self._started = now

    def _finish(self, now):
        if self._phase == "intro":
            self._play("loop", self._clips.loop[self.current], now)
        else:
            self.current = Emotion.IDLE
            self._play("rest", [self._clips.rest], now)
            self._schedule_idle_action(now)

    def _ping_pong(self, index):
        last = len(self._frames) - 1
        if last == 0:
            return 0
        index %= 2 * last
        return index if index <= last else 2 * last - index

    def _schedule_idle_action(self, now):
        self._next_idle_action = now + self._rng.uniform(*BLINK_INTERVAL)

    def _pick_idle_action(self):
        roll = self._rng.random()
        if roll < GLANCE_CHANCE:
            return self._rng.choice(self._clips.glances)
        if roll < GLANCE_CHANCE + DOUBLE_BLINK_CHANCE:
            return self._clips.double_blink
        return self._clips.blink


class EyeMotion:
    """Co giãn và dịch cả đôi mắt: thở, chăm chú nghe, nhìn lên khi nghĩ, nhún khi nói."""

    SMOOTHING = 8.0  # Càng lớn, chuyển động càng nhanh đạt đích

    def __init__(self, now):
        self._last = now
        self.scale_x = self.scale_y = 1.0
        self.dx = self.dy = 0.0

    @staticmethod
    def _target(now, activity):
        breath = 2.0 * math.sin(now * math.tau / 4.0)
        if activity == Activity.LISTENING:
            return 1.08, 1.08, 0.0, breath
        if activity == Activity.THINKING:
            return 0.95, 0.95, 12.0 * math.sin(now * math.tau / 2.5), -16.0
        if activity == Activity.SPEAKING:
            bounce = abs(math.sin(now * math.pi * 2.5))
            return 1.0 - 0.03 * bounce, 1.0 + 0.07 * bounce, 0.0, -5.0 * bounce
        return 1.0, 1.0, 0.0, breath

    def update(self, now, activity):
        blend = 1.0 - math.exp(-self.SMOOTHING * max(0.0, now - self._last))
        self._last = now
        scale_x, scale_y, dx, dy = self._target(now, activity)
        self.scale_x += (scale_x - self.scale_x) * blend
        self.scale_y += (scale_y - self.scale_y) * blend
        self.dx += (dx - self.dx) * blend
        self.dy += (dy - self.dy) * blend


class Eyes:
    def __init__(self, directory, size, now):
        self._size = size
        self._animator = EyeAnimator(EyeClips(directory, size), now)
        self._motion = EyeMotion(now)
        self._rgb = pygame.Surface(size, depth=24)
        log("EYES", "Đã nạp animation mắt")

    def draw(self, target, now, emotion, activity):
        width, height = self._size
        self._rgb.blit(self._animator.update(now, emotion), (0, 0))
        motion = self._motion
        motion.update(now, activity)
        scaled_size = (round(width * motion.scale_x), round(height * motion.scale_y))
        scaled = pygame.transform.smoothscale(self._rgb, scaled_size)
        target.fill((0, 0, 0))
        target.blit(scaled, (
            round((width - scaled_size[0]) / 2 + motion.dx),
            round((height - scaled_size[1]) / 2 + motion.dy),
        ))
