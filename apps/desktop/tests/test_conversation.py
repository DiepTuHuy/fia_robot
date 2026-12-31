from fia.application.conversation import Conversation
from fia.application.mood import Mood


class Fake:
    """Ghi lại mọi lời gọi, dùng cho mic, STT, chat, TTS và nhạc."""

    def __init__(self, reply=(), text="xin chào", audio="a.wav", play_ok=True):
        self.reply, self.text, self.audio, self.play_ok = reply, text, audio, play_ok
        self.said, self.calls = [], []
        self.speaking = False

    def listen(self): return self.audio
    def transcribe(self, _): return self.text
    def stream(self, _):
        for chunk in self.reply:
            if isinstance(chunk, Exception):
                raise chunk
            yield chunk
    def speak(self, text): self.said.append(text)
    def interrupt(self): self.calls.append("interrupt")
    def is_speaking(self): return self.speaking
    def is_playing(self): return False
    def play_from_youtube(self, title): self.calls.append(("play", title)); return self.play_ok
    def stop(self): self.calls.append("stop")
    def change_volume(self, amount): self.calls.append(("volume", amount))
    def resume(self): self.calls.append("resume")


def run(**kwargs):
    fake, mood = Fake(**kwargs), Mood()
    conversation = Conversation(fake, fake, fake, fake, fake, mood)
    conversation._resume_music = True
    conversation.run_turn()
    conversation.update()
    return fake, mood, conversation


def test_reply_and_emotion():
    fake, mood, conversation = run(reply=["[ANGER] Hứ. ", "Kệ bạn."])
    assert fake.said == ["Dạ?", "Hứ.", "Kệ bạn."]
    assert mood.emotion == "angry"
    assert not conversation.busy


def test_volume():
    fake, *_ = run(reply=["[VOL: UP] Nè. [VOL: DOWN]"])
    assert fake.calls[:2] == [("volume", 20), ("volume", -20)]


def test_play_replaces_old_music():
    fake, *_ = run(reply=["Dạ [PLAY_MUSIC: A]"])
    assert fake.calls == [("play", "A")]
    assert fake.said == ["Dạ?", "Dạ", "Ok, mở bài A"]


def test_failed_play_is_reported_and_old_music_resumes():
    fake, *_ = run(reply=["[PLAY_MUSIC: A]"], play_ok=False)
    assert "không mở được" in fake.said[-1]
    assert fake.calls[-1] == "resume"


def test_music_waits_for_speech_to_end():
    fake = Fake(reply=["Chào."])
    conversation = Conversation(fake, fake, fake, fake, fake, Mood())
    conversation._resume_music = True
    conversation.run_turn()
    fake.speaking = True
    conversation.update()
    assert "resume" not in fake.calls
    fake.speaking = False
    conversation.update()
    assert fake.calls == ["resume"]


def test_nothing_heard():
    assert run(audio=None)[0].said == ["Hông nghe rõ."]
    assert run(text=None)[0].said == ["Hông nghe rõ."]


def test_chat_failure():
    fake, mood, conversation = run(reply=["Để xem", RuntimeError("mạng")])
    assert fake.said == ["Dạ?", "Để xem", "Fia bị mất kết nối với não bộ..."]
    assert mood.emotion == "sad"
    assert not conversation.busy
