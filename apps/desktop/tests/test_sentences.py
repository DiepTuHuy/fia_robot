from fia.application.sentences import SentenceBuffer, clean_for_speech


def split(chunks):
    buffer = SentenceBuffer()
    out = [s for chunk in chunks for s in buffer.add(chunk)]
    return out + buffer.flush()


def test_sentences_do_not_depend_on_chunks():
    text = "Chào bạn! Giá là 3.5 triệu nhé. Còn gì nữa không?"
    expected = ["Chào bạn!", "Giá là 3.5 triệu nhé.", "Còn gì nữa không?"]
    assert split([text]) == expected
    assert split(text) == expected


def test_first_clause_is_spoken_early():
    text = "Hôm nay trời đẹp lắm bạn ơi, mình đi chơi nha, đi biển nha."
    assert split(text) == ["Hôm nay trời đẹp lắm bạn ơi,", "mình đi chơi nha, đi biển nha."]


def test_clean():
    assert clean_for_speech("**Hay** quá 😂 ❤️") == "Hay quá"
    assert clean_for_speech(" ... ") == ""
