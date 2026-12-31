from fia.devices.microphone import SpeechSegmenter


def feed(pattern):
    segmenter = SpeechSegmenter()
    for i, speech in enumerate(pattern):
        if segmenter.add(bytes([i % 256]), speech):
            return segmenter, i + 1
    return segmenter, None


def test_keeps_audio_before_speech_and_stops_after_silence():
    segmenter, used = feed([False] * 50 + [True] * 40 + [False] * 100)
    assert segmenter.frames[0] == bytes([50 + 4 - 15])
    assert used == 50 + 40 + 25


def test_short_pause_does_not_end_sentence():
    segmenter, used = feed([True] * 20 + [False] * 20 + [True] * 20 + [False] * 25)
    assert used == 85


def test_silence_and_clicks_time_out():
    for pattern in ([False] * 400, ([True] + [False] * 20) * 20):
        segmenter, used = feed(pattern)
        assert used == 266 and not segmenter.frames


def test_long_speech_is_cut():
    segmenter, used = feed([True] * 1000)
    assert len(segmenter.frames) == 500
