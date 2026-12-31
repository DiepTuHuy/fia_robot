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
