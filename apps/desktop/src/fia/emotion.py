class Emotion:
    """Tên cảm xúc, trùng với tên file video trong assets/eyes."""
    IDLE = "idle"
    HAPPY = "happy"
    SAD = "sad"
    SCARE = "scare"
    DISDAIN = "disdain"
    ANGRY = "angry"

    ALL = (IDLE, HAPPY, SAD, SCARE, DISDAIN, ANGRY)


class Activity:
    """Fia đang làm gì. Mắt dùng để thêm chuyển động lên trên cảm xúc."""
    NONE = "none"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
