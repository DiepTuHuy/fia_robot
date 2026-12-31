import threading
import time

from fia.services.text_to_speech import TextToSpeech


class FakeTTS(TextToSpeech):
    def __init__(self, temp_dir):
        self.made, self.played, self.release = [], [], threading.Event()
        super().__init__(temp_dir)

    def _synthesize(self, text, path):
        if text == "lỗi":
            raise RuntimeError("mất mạng")
        path.write_text(text, encoding="utf-8")
        self.made.append(text)

    def _play(self, generation, path):
        self._playing = True
        text = path.read_text(encoding="utf-8")
        while not self.release.wait(0.01):
            if not self._is_current(generation):
                return
        self.played.append(text)


def wait_for(condition):
    deadline = time.monotonic() + 3
    while not condition():
        assert time.monotonic() < deadline, "quá thời gian"
        time.sleep(0.01)


def test_next_sentence_is_prepared_while_playing(tmp_path):
    tts = FakeTTS(tmp_path)
    for text in ("một", "lỗi", "hai", "ba"):
        tts.speak(text)
    wait_for(lambda: tts.made == ["một", "hai", "ba"] and tts.is_playing())
    assert tts.played == [] and tts.is_speaking()
    tts.release.set()
    wait_for(lambda: not tts.is_speaking())
    assert tts.played == ["một", "hai", "ba"]
    assert list(tmp_path.iterdir()) == []


def test_interrupt_drops_everything_then_speaks_again(tmp_path):
    tts = FakeTTS(tmp_path)
    for i in range(8):
        tts.speak(str(i))
    wait_for(tts.is_playing)
    tts.interrupt()
    wait_for(lambda: not tts.is_speaking())
    assert tts.played == [] and not tts.is_playing()
    tts.release.set()
    tts.speak("mới")
    wait_for(lambda: tts.played == ["mới"])
