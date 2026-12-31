import random

import numpy as np
import pygame
import pytest

from fia import config
from fia.emotion import Activity, Emotion
from fia.presentation.eyes import EyeAnimator, EyeClips, Eyes

FRAME = 1 / 60


@pytest.fixture(scope="module")
def clips():
    pygame.init()
    return EyeClips(config.EYES_DIR, config.SCREEN_SIZE)


def pixels(surface):
    return pygame.surfarray.array2d(surface).astype(int)


def difference(a, b):
    return np.abs(pixels(a) - pixels(b)).mean()


def play(clips, timeline, seed=1):
    """timeline: danh sách (số giây, cảm xúc). Trả về mọi khung hình đã hiện."""
    animator = EyeAnimator(clips, 0.0, random.Random(seed))
    frames, tick = [], 0
    for seconds, emotion in timeline:
        for _ in range(int(seconds / FRAME)):
            tick += 1
            frames.append(animator.update(tick * FRAME + 1e-6, emotion))
    return frames, animator


@pytest.mark.parametrize("emotion", [e for e in Emotion.ALL if e != Emotion.IDLE])
@pytest.mark.parametrize("hold", [0.2, 1.3, 2.0, 2.7])
def test_no_jump_when_changing_emotion(clips, emotion, hold):
    other = Emotion.HAPPY if emotion != Emotion.HAPPY else Emotion.ANGRY
    frames, animator = play(clips, [(0.1, "idle"), (hold, emotion), (3, other), (3, "idle")])
    assert animator.current == Emotion.IDLE
    # Bước lớn nhất có sẵn trong video, cho phép tua nhanh gấp 3
    natural = max(
        difference(a, b)
        for name in (emotion, other)
        for clip in (clips.intro[name], clips.loop[name], clips.outro[name])
        for a, b in zip(clip, clip[1:])
    )
    assert max(difference(a, b) for a, b in zip(frames, frames[1:])) <= natural * 2.1


def test_eyes_stay_open_most_of_the_time_when_idle(clips):
    frames, _ = play(clips, [(60, "idle")])
    resting = sum(f is clips.rest for f in frames) / len(frames)
    assert resting > 0.6
    assert any(f is clips.blink[15] for f in frames)


def test_speed_does_not_depend_on_fps(clips):
    for step in (1 / 30, 1 / 144):
        animator, now = EyeAnimator(clips, 0.0, random.Random(1)), 0.0
        while now < 1.0:
            now += step
            frame = animator.update(now, Emotion.HAPPY)
        assert any(frame is f for f in clips.loop[Emotion.HAPPY][10:20])


def test_draw_every_activity(clips):
    eyes = Eyes(config.EYES_DIR, config.SCREEN_SIZE, 0.0)
    canvas = pygame.Surface(config.SCREEN_SIZE, depth=32)
    seen = set()
    for i, activity in enumerate((Activity.NONE, Activity.LISTENING, Activity.THINKING, Activity.SPEAKING)):
        for tick in range(60):
            eyes.draw(canvas, i + tick * FRAME, Emotion.IDLE, activity)
        seen.add(pygame.image.tobytes(canvas, "RGB"))
        edge = pygame.surfarray.array3d(canvas)
        assert edge.max() > 200
        assert max(edge[0].max(), edge[-1].max(), edge[:, 0].max(), edge[:, -1].max()) == 0
    assert len(seen) == 4
