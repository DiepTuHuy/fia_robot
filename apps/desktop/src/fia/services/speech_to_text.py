"""Chuyển giọng nói thành chữ."""
import google.generativeai as genai
import speech_recognition as sr

from fia import config
from fia.log import log

GEMINI_PROMPT = (
    "Chép lại chính xác lời nói trong đoạn ghi âm. Người nói dùng tiếng Việt, "
    "có thể xen từ tiếng Anh; giữ nguyên từ tiếng Anh. "
    "Chỉ trả về lời nói. Nếu không có lời nói, trả về chuỗi rỗng."
)


class SpeechToText:
    """FIA_STT=google (mặc định) hoặc gemini. Gemini lỗi thì dùng Google."""

    def __init__(self):
        self._recognizer = sr.Recognizer()
        self._use_gemini = config.STT_ENGINE == "gemini" and bool(config.GEMINI_API_KEY)

    def transcribe(self, wav_path):
        text = None
        if self._use_gemini:
            try:
                text = self._gemini(wav_path)
            except Exception as e:
                log("STT_ERROR", f"Gemini lỗi, chuyển sang Google: {e}")
                text = self._google(wav_path)
        else:
            text = self._google(wav_path)
        if text:
            log("STT", f"Nghe được: {text}")
        return text or None

    def _google(self, wav_path):
        try:
            with sr.AudioFile(str(wav_path)) as source:
                audio = self._recognizer.record(source)
            return self._recognizer.recognize_google(audio, language="vi-VN").strip()
        except sr.UnknownValueError:
            log("STT", "Không nhận ra lời nói.")
        except OSError as e:
            log("STT_ERROR", f"Không chạy được bộ mã hóa FLAC: {e}. Trên macOS: brew install flac")
        except Exception as e:
            log("STT_ERROR", f"Lỗi nhận dạng: {e}")
        return None

    def _gemini(self, wav_path):
        genai.configure(api_key=config.GEMINI_API_KEY)
        with open(wav_path, "rb") as f:
            audio = {"mime_type": "audio/wav", "data": f.read()}
        response = genai.GenerativeModel(config.GEMINI_MODEL).generate_content(
            [GEMINI_PROMPT, audio], generation_config={"temperature": 0}
        )
        return response.text.strip()
