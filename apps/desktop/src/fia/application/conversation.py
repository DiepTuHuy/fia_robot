"""Một lượt hội thoại: nghe, nhận dạng, hỏi Gemini, trả lời và chạy lệnh."""
import threading
import time

from fia.application.reply_parser import Command, SetEmotion, Speech, parse_reply
from fia.application.sentences import SentenceBuffer
from fia.emotion import Activity, Emotion
from fia.log import log

VOLUME_STEP = 20


class Conversation:
    def __init__(self, microphone, stt, chat, tts, music, mood):
        self._microphone = microphone
        self._stt = stt
        self._chat = chat
        self._tts = tts
        self._music = music
        self._mood = mood
        self._phase = Activity.NONE
        self._resume_music = False
        self.busy = False

    @property
    def activity(self):
        if self._tts.is_playing():
            return Activity.SPEAKING
        return self._phase

    def start(self):
        """Bắt đầu nghe. Nếu Fia đang nói thì ngắt lời."""
        if self.busy:
            return
        self.busy = True
        self._tts.interrupt()
        if self._music.is_playing():
            self._music.pause()
            self._resume_music = True
        # daemon: đóng cửa sổ lúc đang nghe vẫn thoát được
        threading.Thread(target=self.run_turn, daemon=True).start()

    def update(self):
        """Gọi mỗi khung hình: phát lại nhạc khi Fia đã nói xong."""
        if self._resume_music and not self.busy and not self._tts.is_speaking():
            self._resume_music = False
            self._music.resume()

    def run_turn(self):
        self.busy = True
        try:
            self._mood.reset()
            self._phase = Activity.LISTENING
            audio = self._microphone.listen()

            self._phase = Activity.THINKING
            text = self._stt.transcribe(audio) if audio else None
            if not text:
                self._tts.speak("Hông nghe rõ.")
                return

            self._tts.speak("Dạ?")
            self._reply(text)
        except Exception as e:
            log("ERROR", f"Lỗi hội thoại: {e}")
        finally:
            self._phase = Activity.NONE
            self.busy = False

    def _reply(self, text):
        sentences = SentenceBuffer()
        try:
            for event in parse_reply(self._chat.stream(text)):
                if isinstance(event, Speech):
                    self._speak_all(sentences.add(event.text))
                elif isinstance(event, SetEmotion):
                    self._set_emotion(event.emotion)
                elif isinstance(event, Command):
                    self._speak_all(sentences.flush())
                    self._set_emotion(Emotion.HAPPY)
                    self._run_command(event)
        except Exception as e:
            log("CHAT_ERROR", f"Lỗi Gemini: {e}")
            self._set_emotion(Emotion.SAD)
            self._speak_all(sentences.flush())
            self._tts.speak("Fia bị mất kết nối với não bộ...")
            return
        self._speak_all(sentences.flush())

    def _speak_all(self, sentences):
        for sentence in sentences:
            self._tts.speak(sentence)

    def _set_emotion(self, emotion):
        self._mood.set_from_reply(emotion, time.monotonic())

    def _run_command(self, command):
        if command.name == "PLAY_MUSIC" and command.argument:
            self._tts.speak(f"Ok, mở bài {command.argument}")
            if self._music.play_from_youtube(command.argument):
                self._resume_music = False
            else:
                self._tts.speak(f"Fia không mở được bài {command.argument} rồi.")
        elif command.name == "STOP_MUSIC":
            self._music.stop()
            self._resume_music = False
            self._tts.speak("Đã dừng nhạc.")
        elif command.name == "VOL":
            step = {"UP": VOLUME_STEP, "DOWN": -VOLUME_STEP}.get(command.argument.upper())
            if step:
                self._music.change_volume(step)
