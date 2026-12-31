import random

import numpy as np
import pygame
import pytest

from fia.emotion import Activity, Emotion
from fia.presentation.acting import BEATS, GESTURES, STYLES
from fia.presentation.expressions import EXPRESSIONS, FIELDS
from fia.presentation.face import Face
from fia.presentation.props import PROPS

SIZE = 240


def advance(face, now, seconds, emotion, activity=Activity.NONE, fps=60, paint=True):
    """Chạy liên tục, trả về thời điểm cuối và thông số của từng khung hình."""
    if not paint:
        face._paint = lambda now, closed: None
        face._painter.finish = lambda: None
    history = []
    for _ in range(round(seconds * fps)):
        now += 1 / fps
        face.draw(now, emotion, activity)
        history.append(face._shape.value.copy())
    return now, np.array(history)


@pytest.fixture(scope="module", autouse=True)
def display():
    pygame.init()


def test_every_emotion_has_an_expression():
    assert set(EXPRESSIONS) == set(Emotion.ALL)
    assert len(Emotion.ALL) == len(set(Emotion.ALL)) >= 126


def test_names_exist():
    assert {name for e in EXPRESSIONS.values() for name in e.props} <= set(PROPS)
    assert {e.style for e in EXPRESSIONS.values()} <= set(STYLES)
    for style in STYLES.values():
        assert set(style.beats) <= set(BEATS)
        assert set(style.gestures) <= set(GESTURES)
    assert {field for beat in BEATS.values() for field in beat} <= set(FIELDS)


def test_emotions_are_distinct():
    looks = {(e.values, e.props) for e in EXPRESSIONS.values()}
    assert len(looks) == len(EXPRESSIONS)


@pytest.mark.parametrize("emotion", Emotion.ALL)
def test_emotion_is_visible_and_centered(emotion):
    face = Face(SIZE, 0.0, random.Random(1))
    now = 0.0
    for _ in range(20):
        now, _ = advance(face, now, 0.1, emotion, fps=10)
        assert pygame.surfarray.array3d(face.surface).max() > 150
        for x, y in face._painter.eyes:
            assert 10 < x < 230 and 10 < y < 230


@pytest.mark.parametrize("emotion", Emotion.ALL)
def test_emotion_never_freezes(emotion):
    """Dáng mặt phải tiếp tục biến đổi, không chỉ dời cả khuôn mặt."""
    face = Face(SIZE, 0.0, random.Random(3))
    _, history = advance(face, 0.0, 20, emotion, fps=30, paint=False)
    # Quy góc, tỉ lệ và độ khép mí về cùng thang với độ dài trong khung 240x240
    lengths = ("w", "h", "dx", "dy", "x", "y", "gap", "r", "g", "b")
    scale = [1 if f.startswith("mouth_") or f.split("_")[-1] in lengths else 30 for f in FIELDS]
    history = history * scale
    window = 4 * 30
    for start in range(30, len(history) - window, 15):
        part = history[start:start + window]
        assert np.ptp(part, axis=0).max() > 2


def test_random_changes_never_jump():
    rng = random.Random(7)
    face = Face(SIZE, 0.0, random.Random(1))
    now, last = 0.0, None
    spans = np.ptp([e.values for e in EXPRESSIONS.values()], axis=0) + 0.3
    for _ in range(150):
        emotion = rng.choice(Emotion.ALL)
        activity = rng.choice((Activity.NONE, Activity.NONE, Activity.LISTENING, Activity.SPEAKING))
        now, history = advance(face, now, rng.uniform(0.03, 0.4), emotion, activity, paint=False)
        if last is not None:
            history = np.vstack([last, history])
        # Không thông số nào đi quá 30% quãng đường lớn nhất trong một khung hình
        assert (np.abs(np.diff(history, axis=0)).max(axis=0) / spans).max() < 0.3
        last = history[-1:]


def test_speed_does_not_depend_on_fps():
    results = []
    for fps in (30, 60, 120):
        face = Face(SIZE, 0.0, random.Random(1))
        advance(face, 0.0, 0.2, Emotion.ANGRY, fps=fps, paint=False)
        results.append(face._shape.value)
    assert np.abs(results[0] - results[2]).max() < 4
    assert np.abs(results[1] - results[2]).max() < 4


def test_long_pause_is_safe():
    face = Face(SIZE, 0.0)
    face.draw(3600.0, "cry", Activity.NONE)
    face.draw(3500.0, "cry", Activity.SPEAKING)
    assert np.isfinite(face._shape.value).all()


def test_looks_at_the_pointer():
    def eyes(pointer):
        face = Face(SIZE, 0.0, random.Random(1))
        for i in range(40):
            face.draw(i / 60, Emotion.IDLE, pointer=pointer)
        return face._painter.eyes[0]
    assert eyes((0, 120))[0] < eyes((240, 120))[0] - 20


def test_speaking_moves_the_mouth():
    face = Face(SIZE, 0.0, random.Random(1))
    now, _ = advance(face, 0.0, 0.8, Emotion.IDLE, Activity.SPEAKING)
    openings = set()
    for _ in range(20):
        now, _ = advance(face, now, 1 / 60, Emotion.IDLE, Activity.SPEAKING)
        mouth = pygame.surfarray.array3d(face.surface)[90:150, 155:215].max(axis=2)
        openings.add(int((mouth > 150).sum()) // 20)
    assert len(openings) > 3
