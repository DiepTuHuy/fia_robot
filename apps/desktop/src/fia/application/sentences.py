"""Gom các đoạn văn bản stream thành câu để đọc thành tiếng."""
import re

# Dấu câu chỉ kết thúc câu khi có khoảng trắng theo sau, để "3.5" không bị cắt
SENTENCE_END = re.compile(r"[.!?…]+[\"')]*\s+|\n+")
CLAUSE_END = re.compile(r"[,;:]\s+")
# Câu đầu tiên được cắt sớm ở dấu phẩy để Fia trả lời nhanh hơn
FIRST_CLAUSE_MIN_LENGTH = 25

MARKDOWN = re.compile(r"[*_`#~]+")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+")


def clean_for_speech(text):
    text = EMOJI.sub("", MARKDOWN.sub("", text))
    text = re.sub(r"\s+", " ", text).strip()
    return text if any(c.isalnum() for c in text) else ""


class SentenceBuffer:
    def __init__(self):
        self._text = ""
        self._emitted = False

    def add(self, text):
        self._text += text
        sentences = []
        while True:
            cut = self._find_cut()
            if cut is None:
                return sentences
            self._take(cut, sentences)

    def flush(self):
        sentences = []
        self._take(len(self._text), sentences)
        return sentences

    def _find_cut(self):
        match = SENTENCE_END.search(self._text)
        if match:
            return match.end()
        if not self._emitted:
            match = CLAUSE_END.search(self._text, FIRST_CLAUSE_MIN_LENGTH)
            if match:
                return match.end()
        return None

    def _take(self, cut, sentences):
        sentence = clean_for_speech(self._text[:cut])
        self._text = self._text[cut:]
        if sentence:
            self._emitted = True
            sentences.append(sentence)
