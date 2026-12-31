"""Điểm khởi chạy: tạo từng tầng và nối chúng với nhau."""
import tempfile
import time

import pygame

from fia import config
from fia.application.conversation import Conversation
from fia.application.mood import Mood
from fia.devices.camera import FaceCamera
from fia.devices.microphone import Microphone
from fia.log import log
from fia.presentation.app import App
from fia.presentation.eyes import Eyes
from fia.presentation.window import RobotWindow
from fia.services.chat import GeminiChat
from fia.services.music_player import MusicPlayer
from fia.services.speech_to_text import SpeechToText
from fia.services.text_to_speech import TextToSpeech


def main():
    log("SYSTEM", "Khởi động Fia...")
    pygame.init()
    if not pygame.mixer.get_init():
        log("SYSTEM", "Không mở được loa, Fia sẽ không có tiếng.")

    with tempfile.TemporaryDirectory(prefix="fia_", ignore_cleanup_errors=True) as temp_dir:
        window = RobotWindow(config.WINDOW_TITLE, config.SCREEN_SIZE)
        eyes = Eyes(config.EYES_DIR, config.SCREEN_SIZE, time.monotonic())
        tts = TextToSpeech(temp_dir)
        music = MusicPlayer(temp_dir)
        mood = Mood()
        camera = FaceCamera()
        conversation = Conversation(
            Microphone(temp_dir), SpeechToText(), GeminiChat(), tts, music, mood
        )
        camera.start()
        tts.speak("Fia đã sẵn sàng.")
        try:
            App(window, eyes, mood, conversation, tts, camera, config.FPS).run()
        except KeyboardInterrupt:
            pass
        finally:
            camera.stop()
            tts.interrupt()
            music.stop()
            pygame.quit()


if __name__ == "__main__":
    main()
