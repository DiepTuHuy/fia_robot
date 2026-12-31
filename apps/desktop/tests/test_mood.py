from fia.application.mood import Mood


def tick(mood, now, face=False, busy=False, speaking=False):
    mood.update(now, face_detected=face, busy=busy, speaking=speaking)
    return mood.emotion


def test_face_seen_then_lost():
    mood = Mood()
    assert tick(mood, 0) == "idle"
    assert tick(mood, 1, face=True) == "happy"
    assert tick(mood, 7.9, face=True) == "happy"
    assert tick(mood, 8.1, face=True) == "idle"
    assert tick(mood, 10) == "scare"
    assert tick(mood, 17.1) == "sad"


def test_reply_emotion_lasts_until_speech_ends():
    mood = Mood()
    mood.set_from_reply("angry", 0)
    assert tick(mood, 10, speaking=True) == "angry"
    assert tick(mood, 13.9) == "angry"
    assert tick(mood, 14.1) == "idle"


def test_camera_is_ignored_while_busy():
    mood = Mood()
    assert tick(mood, 1, face=True, busy=True) == "idle"
    assert tick(mood, 2, face=True) == "happy"


def test_gets_bored_then_sleeps_then_wakes():
    mood = Mood()
    seen = [tick(mood, second) for second in range(130)]
    assert set(seen[:9]) == {"idle"}
    assert len(set(seen[:90])) > 2
    assert seen[95] == "bored" and seen[110] == "sleepy" and seen[125] == "sleep"
    assert tick(mood, 131, face=True) == "happy"


def test_leaving_does_not_wake():
    mood = Mood()
    for second in range(140):
        tick(mood, second, face=True)
    assert mood.emotion == "sleep"
    assert tick(mood, 141) == "sleep"
    mood.reset()
    assert mood.emotion == "idle"


def test_dances_to_music_but_reply_wins():
    mood = Mood()
    mood.update(1, face_detected=False, busy=False, speaking=False, music=True)
    assert mood.emotion == "music"
    mood.set_from_reply("angry", 2)
    mood.update(2, face_detected=False, busy=False, speaking=False, music=True)
    assert mood.emotion == "angry"


def test_sadness_ends():
    mood = Mood()
    tick(mood, 1, face=True)
    assert tick(mood, 2) == "scare"
    assert tick(mood, 10) == "sad"
    assert tick(mood, 22) == "idle"
