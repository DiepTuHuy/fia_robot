import random

import numpy as np
import pygame
import pytest

from fia.emotion import Activity, Emotion
from fia.presentation.expressions import EXPRESSIONS
from fia.presentation.face import Face

SIZE = 240


def advance(face, canvas, now, seconds, emotion, activity=Activity.NONE, fps=60):
    """Vẽ liên tục, trả về thời điểm cuối và thông số của từng khung hình."""
    history = []
    for _ in range(round(seconds * fps)):
        now += 1 / fps
        face.draw(canvas, now, emotion, activity)
        history.append(face._shape.value.copy())
    return now, np.array(history)


@pytest.fixture(scope="module", autouse=True)
def display():
    pygame.init()


@pytest.fixture
def canvas():
    return pygame.Surface((SIZE, SIZE), depth=32)


def test_every_emotion_has_an_expression():
    assert set(EXPRESSIONS) == set(Emotion.ALL)
    assert len(Emotion.ALL) == len(set(Emotion.ALL))


@pytest.mark.parametrize("emotion", Emotion.ALL)
def test_emotion_is_visible_and_distinct(canvas, emotion):
    face = Face(SIZE, 0.0, random.Random(1))
    advance(face, canvas, 0.0, 1.0, emotion)
    pixels = pygame.surfarray.array3d(canvas)
    assert pixels.max() > 150
    target = np.array(EXPRESSIONS[emotion].values)
    assert np.abs(face._shape.value - target).max() < 1.5
    for other in Emotion.ALL:
        if other != emotion:
            a, b = EXPRESSIONS[emotion], EXPRESSIONS[other]
            assert (a.values, a.props) != (b.values, b.props)


def test_random_changes_never_jump(canvas):
    rng = random.Random(7)
    face = Face(SIZE, 0.0, random.Random(1))
    now, last = 0.0, None
    for _ in range(40):
        emotion = rng.choice(Emotion.ALL)
        activity = rng.choice((Activity.NONE, Activity.NONE, Activity.LISTENING, Activity.SPEAKING))
        now, history = advance(face, canvas, now, rng.uniform(0.03, 0.4), emotion, activity)
        if last is not None:
            history = np.vstack([last, history])
        # Không thông số hình dáng nào đi quá 30% quãng đường lớn nhất trong một khung hình
        spans = np.ptp([e.values for e in EXPRESSIONS.values()], axis=0) + 1e-9
        assert (np.abs(np.diff(history, axis=0)).max(axis=0) / spans).max() < 0.3
        last = history[-1:]


def test_speed_does_not_depend_on_fps(canvas):
    results = []
    for fps in (30, 60, 120):
        face = Face(SIZE, 0.0, random.Random(1))
        advance(face, canvas, 0.0, 0.2, Emotion.ANGRY, fps=fps)
        results.append(face._shape.value)
    assert np.abs(results[0] - results[2]).max() < 4
    assert np.abs(results[1] - results[2]).max() < 4


def test_long_pause_is_safe(canvas):
    face = Face(SIZE, 0.0)
    face.draw(canvas, 3600.0, Emotion.CRY, Activity.NONE)
    face.draw(canvas, 3500.0, Emotion.CRY, Activity.SPEAKING)
    assert np.isfinite(face._shape.value).all()


def test_speaking_moves_the_mouth(canvas):
    face = Face(SIZE, 0.0, random.Random(1))
    now, _ = advance(face, canvas, 0.0, 0.8, Emotion.IDLE, Activity.SPEAKING)
    openings = set()
    for _ in range(20):
        now, _ = advance(face, canvas, now, 1 / 60, Emotion.IDLE, Activity.SPEAKING)
        mouth = pygame.surfarray.array3d(canvas)[100:140, 160:200].max(axis=2)
        openings.add(int((mouth > 150).sum()) // 20)
    assert len(openings) > 3
