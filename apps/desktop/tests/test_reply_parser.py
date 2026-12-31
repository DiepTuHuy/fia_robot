from fia.application.reply_parser import Command, SetEmotion, Speech, parse_reply

REPLY = "[EXCITED] Ok nè! [PLAY_MUSIC: Lạc Trôi] Nghe đi. [vol: up][SAD] Hết [STOP_MUSIC]"


def normalize(chunks):
    events = list(parse_reply(chunks))
    speech = "".join(e.text for e in events if isinstance(e, Speech))
    return speech, [e for e in events if not isinstance(e, Speech)]


def test_reply():
    assert normalize([REPLY]) == (" Ok nè!  Nghe đi.  Hết ", [
        SetEmotion("excited"), Command("PLAY_MUSIC", "Lạc Trôi"), Command("VOL", "up"),
        SetEmotion("sad"), Command("STOP_MUSIC"),
    ])


def test_tag_split_anywhere():
    expected = normalize([REPLY])
    for i in range(len(REPLY)):
        assert normalize([REPLY[:i], REPLY[i:]]) == expected
    assert normalize(REPLY) == expected


def test_unknown_and_unfinished_tags_are_silent():
    assert normalize(["[KHÔNG CÓ] Chào [PLAY_"]) == (" Chào ", [])


def test_long_bracket_is_text():
    assert "x" * 300 in normalize(["a [" + "x" * 300])[0]


def test_every_emotion_in_the_prompt_is_understood():
    import re

    from fia.services.chat import SYSTEM_INSTRUCTION

    section = SYSTEM_INSTRUCTION.split("HỆ THỐNG LỆNH")[0]
    tags = re.findall(r"\[[A-Z]+\]", section)
    assert len(tags) > 15
    for tag in tags:
        assert normalize([tag])[1] == [SetEmotion(tag[1:-1].lower())]
