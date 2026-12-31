from fia.application.mood import PET_LEVELS, POKE_LEVELS, ROUTINES, WOKEN, Mood
from fia.emotion import Emotion, Touch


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


def test_lives_then_gets_bored_and_sleeps():
    mood = Mood()
    seen = [tick(mood, second) for second in range(200)]
    assert set(seen[:5]) == {"idle"}
    assert len(set(seen[:150])) > 6
    assert [seen[t] for t in (155, 168, 180, 190)] == ["bored", "yawn", "sleepy", "sleep"]
    assert tick(mood, 201, face=True) == "happy"


def test_routines_use_known_emotions():
    names = {name for routine in ROUTINES for name in routine}
    assert names | set(PET_LEVELS) | set(POKE_LEVELS) | {WOKEN} <= set(Emotion.ALL)


def test_leaving_does_not_wake():
    mood = Mood()
    for second in range(210):
        tick(mood, second, face=True)
    assert mood.emotion == "sleep"
    assert tick(mood, 211) == "sleep"
    mood.reset()
    assert mood.emotion == "idle"


def test_petting_feels_better_over_time():
    mood = Mood()
    seen = []
    for tenth in range(150):
        mood.touch(Touch.STROKE, tenth / 10)
        seen.append(tick(mood, tenth / 10))
    assert list(dict.fromkeys(seen)) == ["petted", "cuddle", "love"]
    assert tick(mood, 17) == "idle"


def test_poking_annoys_and_petting_calms():
    mood = Mood()
    seen = []
    for second in range(5):
        mood.touch(Touch.POKE, second)
        seen.append(mood.emotion)
    assert seen == ["surprised", "giggle", "playful", "annoyed", "angry"]
    mood.touch(Touch.STROKE, 5)
    assert mood.emotion == "petted"
    mood.touch(Touch.POKE, 6)
    assert mood.emotion == "surprised"
    mood.touch(Touch.SHAKE, 7)
    assert mood.emotion == "dizzy"


def test_poke_while_asleep_wakes_grumpy():
    mood = Mood()
    for second in range(200):
        tick(mood, second)
    mood.touch(Touch.POKE, 200)
    assert tick(mood, 201) == "grumpy"
    assert tick(mood, 203) == "idle"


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
