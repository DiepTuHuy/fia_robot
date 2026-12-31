class Emotion:
    """Tên cảm xúc. Hình dáng của từng cảm xúc nằm ở presentation/expressions.py."""
    IDLE = "idle"
    HAPPY = "happy"
    LAUGH = "laugh"
    EXCITED = "excited"
    LOVE = "love"
    SHY = "shy"
    PROUD = "proud"
    WINK = "wink"
    AWE = "awe"
    COOL = "cool"
    MUSIC = "music"
    SURPRISED = "surprised"
    CURIOUS = "curious"
    CONFUSED = "confused"
    THINKING = "thinking"
    DISDAIN = "disdain"
    ANGRY = "angry"
    FURIOUS = "furious"
    SAD = "sad"
    CRY = "cry"
    SCARE = "scare"
    DIZZY = "dizzy"
    SICK = "sick"
    BORED = "bored"
    SLEEPY = "sleepy"
    SLEEP = "sleep"

    ALL = (
        IDLE, HAPPY, LAUGH, EXCITED, LOVE, SHY, PROUD, WINK, AWE, COOL, MUSIC, SURPRISED, CURIOUS,
        CONFUSED, THINKING, DISDAIN, ANGRY, FURIOUS, SAD, CRY, SCARE, DIZZY, SICK, BORED, SLEEPY,
        SLEEP,
    )


class Activity:
    """Fia đang làm gì. Khuôn mặt dùng để thêm chuyển động lên trên cảm xúc."""
    NONE = "none"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
