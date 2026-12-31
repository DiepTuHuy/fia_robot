"""Thu âm một câu nói, tự dừng khi người dùng nói xong."""
import wave
from collections import deque
from pathlib import Path

import webrtcvad

from fia.log import log

SAMPLE_RATE = 16000
BLOCK_MS = 30
BLOCK_SIZE = SAMPLE_RATE * BLOCK_MS // 1000


def _blocks(seconds):
    return int(seconds * 1000 / BLOCK_MS)


class SpeechSegmenter:
    """Tìm điểm đầu và điểm cuối của câu nói từ các khối âm thanh 30 ms."""

    PRE_ROLL = _blocks(0.45)        # Giữ lại phần ngay trước khi phát hiện tiếng nói
    START_SPEECH = _blocks(0.12)    # Cần ít nhất chừng này tiếng nói, để bỏ qua tiếng gõ
    END_SILENCE = _blocks(0.75)
    MAX_LENGTH = _blocks(15)
    START_TIMEOUT = _blocks(8)

    def __init__(self):
        self.frames = []
        self._recent = deque(maxlen=self.PRE_ROLL)
        self._waited = 0
        self._silence = 0

    def add(self, block, is_speech):
        """Trả về True khi nên dừng thu."""
        if self.frames:
            self.frames.append(block)
            self._silence = 0 if is_speech else self._silence + 1
            return self._silence >= self.END_SILENCE or len(self.frames) >= self.MAX_LENGTH

        self._recent.append((block, is_speech))
        if sum(speech for _, speech in self._recent) >= self.START_SPEECH:
            self.frames = [b for b, _ in self._recent]
            return False
        self._waited += 1
        return self._waited >= self.START_TIMEOUT


class Microphone:
    def __init__(self, temp_dir):
        self._path = Path(temp_dir) / "input.wav"
        self._vad = webrtcvad.Vad(3)

    def listen(self):
        """Trả về đường dẫn file wav, hoặc None nếu không có tiếng nói."""
        # Import ở đây: thư viện báo lỗi ngay khi import nếu máy không có âm thanh,
        # và khi đó Fia vẫn phải mở được
        import sounddevice as sd

        log("MIC", "Đang nghe...")
        segmenter = SpeechSegmenter()
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE, channels=1, dtype="int16"
        ) as stream:
            done = False
            while not done:
                data, _ = stream.read(BLOCK_SIZE)
                block = bytes(data)
                done = segmenter.add(block, self._vad.is_speech(block, SAMPLE_RATE))

        if not segmenter.frames:
            log("MIC", "Không nghe thấy gì.")
            return None
        with wave.open(str(self._path), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(SAMPLE_RATE)
            f.writeframes(b"".join(segmenter.frames))
        return self._path
