import time

import numpy as np
import pygame
import pytest

from fia.application.vocalizer import Vocalizer
from fia.emotion import Emotion
from fia.services.sound_bank import CUES, VOICES, render
from fia.services.sound_effects import SoundEffects

RATE = 22050


class FakeSounds:
    def __init__(self):
        self.log = []

    def voice(self, emotion, level):
        self.log.append(emotion)

    def cue(self, emotion, index, level):
        self.log.append((emotion, index))

    def stop(self):
        self.log.append("stop")


def run(vocalizer, start, seconds, emotion, allowed=True):
    for frame in range(round(start * 60), round((start + seconds) * 60)):
        vocalizer.update(frame / 60, frame / 60, emotion, allowed)


def test_every_emotion_has_its_own_sound():
    assert set(VOICES) | set(CUES) == set(Emotion.ALL)
    phrases = [repr(p) for group in VOICES.values() for p in group]
    assert len(set(phrases)) == len(phrases)


@pytest.mark.parametrize("emotion", Emotion.ALL)
def test_sound_is_clean(emotion):
    rng = np.random.default_rng(1)
    for phrase in (*VOICES.get(emotion, ()), *(cue.phrase for cue in CUES.get(emotion, ()))):
        wave = render(phrase, RATE, rng)
        assert np.isfinite(wave).all()
        assert 0.03 < len(wave) / RATE < 4
        assert 0.05 < np.abs(wave).max() <= 1
        assert abs(wave[0]) < 0.05 and abs(wave[-1]) < 0.05     # Không lụp bụp ở đầu và cuối


def test_never_sounds_exactly_the_same():
    rng = np.random.default_rng(1)
    first, second = (render(VOICES["happy"][0], RATE, rng) for _ in range(2))
    assert len(first) != len(second) or not np.allclose(first, second)


def test_cries_on_change_then_now_and_then():
    sounds = FakeSounds()
    vocalizer = Vocalizer(sounds)
    run(vocalizer, 0, 2, "idle")
    assert sounds.log == []
    run(vocalizer, 2, 30, "happy")
    assert sounds.log[:2] == ["stop", "happy"]
    assert 4 <= sounds.log.count("happy") <= 10


def test_silent_while_listening_or_speaking():
    sounds = FakeSounds()
    vocalizer = Vocalizer(sounds)
    run(vocalizer, 0, 1, "idle")
    run(vocalizer, 1, 20, "sneeze", allowed=False)
    assert sounds.log == ["stop"]


def test_cues_follow_the_face():
    sounds = FakeSounds()
    vocalizer = Vocalizer(sounds)
    run(vocalizer, 0, 0.1, "idle")
    run(vocalizer, 2.6, 2.6 * 3, "sneeze")
    assert sounds.log.count(("sneeze", 1)) == 3


def test_plays_on_reserved_channels_and_stops():
    pygame.init()
    if not pygame.mixer.get_init():
        pytest.skip("Máy không có âm thanh")
    sounds = SoundEffects(60)
    sounds.voice("sleep")       # Chỉ có tiếng động, không có câu kêu
    sounds.voice("meditate")
    deadline = time.monotonic() + 3
    while not pygame.mixer.Channel(0).get_busy():
        assert time.monotonic() < deadline
        time.sleep(0.01)
    sounds.toggle_mute()
    time.sleep(0.5)
    assert not pygame.mixer.Channel(0).get_busy()
    sounds.voice("happy")
    time.sleep(0.3)
    assert not pygame.mixer.Channel(0).get_busy()
