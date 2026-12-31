"""Tách câu trả lời của Gemini thành lời nói, cảm xúc và lệnh."""
import re
from dataclasses import dataclass

from fia.emotion import Emotion

MAX_TAG_LENGTH = 200

EMOTION_TAGS = {name.upper(): name for name in Emotion.ALL}
# Tên thẻ của bản cũ
EMOTION_TAGS.update({
    "STATIC": Emotion.IDLE,
    "ANGER": Emotion.ANGRY,
})
COMMAND_PATTERN = re.compile(
    r"\[(PLAY_MUSIC|VOL|STOP_MUSIC)(?::(.*))?\]", re.IGNORECASE | re.DOTALL
)


@dataclass(frozen=True)
class Speech:
    text: str


@dataclass(frozen=True)
class SetEmotion:
    emotion: str


@dataclass(frozen=True)
class Command:
    name: str
    argument: str = ""


def _parse_tag(tag):
    command = COMMAND_PATTERN.fullmatch(tag)
    if command:
        return Command(command.group(1).upper(), (command.group(2) or "").strip())
    emotion = EMOTION_TAGS.get(tag[1:-1].strip().upper())
    return SetEmotion(emotion) if emotion else None


def parse_reply(chunks):
    """Nhận các đoạn văn bản stream, trả về Speech, SetEmotion và Command.

    Thẻ có thể bị cắt giữa hai đoạn, nên phần "[..." chưa đóng được giữ lại
    để ghép với đoạn sau. Thẻ lạ và thẻ dở dang bị bỏ qua.
    """
    buffer = ""
    for chunk in chunks:
        buffer += chunk
        while buffer:
            start = buffer.find("[")
            if start != 0:
                text = buffer if start == -1 else buffer[:start]
                buffer = buffer[len(text):]
                yield Speech(text)
                continue

            end = buffer.find("]")
            if end == -1:
                if len(buffer) <= MAX_TAG_LENGTH:
                    break
                buffer = buffer[1:]  # Quá dài, không phải thẻ
                continue

            event = _parse_tag(buffer[:end + 1])
            buffer = buffer[end + 1:]
            if event:
                yield event
