"""Danh sách cảm xúc. Hình dáng và chuyển động nằm ở presentation/expressions.py."""

CATALOG = {
    "Bình thường": {
        "idle": "bình thường", "curious": "tò mò", "bored": "chán", "content": "mãn nguyện",
        "relieved": "nhẹ nhõm", "meditate": "thiền",
    },
    "Vui": {
        "happy": "vui", "giggle": "cười khúc khích", "laugh": "cười to", "grin": "cười nhe răng",
        "beam": "rạng rỡ", "excited": "phấn khích", "hyper": "tăng động", "cheer": "cổ vũ",
        "celebrate": "ăn mừng", "party": "tiệc tùng", "birthday": "sinh nhật",
        "victory": "chiến thắng", "proud": "tự hào", "hopeful": "hy vọng", "grateful": "biết ơn",
        "awe": "trầm trồ",
    },
    "Tinh nghịch": {
        "wink": "nháy mắt", "playful": "lè lưỡi", "silly": "ngố", "mischief": "tinh quái",
        "smug": "đắc ý", "cool": "ngầu", "whistle": "huýt sáo",
    },
    "Yêu": {
        "love": "yêu", "adore": "mê mẩn", "crush": "cảm nắng", "kiss": "hôn gió",
        "cuddle": "ôm ấp", "petted": "được vuốt ve", "flirt": "thả thính", "shy": "ngại",
        "miss_you": "nhớ nhung", "jealous": "ghen", "heartbroken": "tan nát cõi lòng",
    },
    "Buồn": {
        "sad": "buồn", "cry": "khóc", "sob": "nức nở", "teary": "rưng rưng",
        "moved": "xúc động", "disappointed": "thất vọng", "gloomy": "u ám", "lonely": "cô đơn",
        "hurt": "bị đau", "guilty": "có lỗi", "regret": "hối hận", "pleading": "năn nỉ",
    },
    "Bực": {
        "angry": "giận", "furious": "giận dữ", "rage": "nổi điên", "annoyed": "khó chịu",
        "grumpy": "cáu kỉnh", "pout": "dỗi", "scold": "mắng", "glare": "lườm",
        "stubborn": "bướng", "impatient": "sốt ruột", "offended": "tự ái", "disdain": "khinh",
    },
    "Sợ và bất ngờ": {
        "surprised": "ngạc nhiên", "startled": "giật mình", "shocked": "sốc",
        "mind_blown": "nổ não", "scare": "sợ", "nervous": "lo lắng", "panic": "hoảng loạn",
        "horrified": "kinh hãi", "spooked": "thấy ma", "embarrassed": "xấu hổ",
        "awkward": "gượng gạo", "suspicious": "nghi ngờ",
    },
    "Suy nghĩ": {
        "thinking": "suy nghĩ", "confused": "khó hiểu", "doubt": "hoài nghi",
        "idea": "nảy ra ý tưởng", "enlightened": "ngộ ra", "focused": "tập trung",
        "searching": "tìm kiếm", "loading": "đang xử lý", "calculating": "tính toán",
        "reading": "đọc sách", "daydream": "mơ màng", "remembering": "nhớ lại",
    },
    "Cơ thể": {
        "sleepy": "buồn ngủ", "yawn": "ngáp", "sleep": "ngủ", "tired": "mệt",
        "hungry": "đói", "drooling": "thèm", "eating": "đang ăn", "full": "no nê",
        "thirsty": "khát", "drinking": "uống nước", "cold": "lạnh", "hot": "nóng",
        "sick": "ốm", "fever": "sốt", "masked": "đeo khẩu trang", "sneeze": "hắt xì",
        "hiccup": "nấc cụt", "nauseous": "buồn nôn", "dizzy": "chóng mặt",
        "hypnotized": "bị thôi miên", "fainted": "xỉu", "low_battery": "hết pin",
        "charging": "sạc pin",
    },
    "Hóa thân": {
        "cat": "mèo", "dog": "cún", "bunny": "thỏ", "bear": "gấu", "frog": "ếch",
        "chick": "gà con", "king": "vua", "angel": "thiên thần", "devil": "ác quỷ",
        "wizard": "phù thủy", "pirate": "cướp biển", "ninja": "ninja",
        "detective": "thám tử", "gentleman": "quý ông", "chef": "đầu bếp",
        "graduate": "tốt nghiệp", "santa": "ông già Noel", "vampire": "ma cà rồng",
        "cute": "điệu đà", "nerd": "mọt sách", "alien": "người ngoài hành tinh",
    },
    "Hoạt động": {
        "music": "nhảy theo nhạc", "dj": "chơi nhạc", "singing": "hát", "gaming": "chơi game",
        "workout": "tập gym", "selfie": "chụp ảnh", "football": "chơi bóng",
        "rich": "giàu có", "hacker": "hacker", "glitch": "nhiễu sóng", "rainy": "trời mưa",
        "spring": "hoa rơi", "butterfly": "ngắm bướm", "balloon": "bóng bay",
        "bubbles": "thổi bong bóng", "stargazing": "ngắm sao",
    },
}
LABELS = {name: label for group in CATALOG.values() for name, label in group.items()}


class Emotion:
    """Các cảm xúc mà code gọi tên trực tiếp."""
    IDLE = "idle"
    HAPPY = "happy"
    SAD = "sad"
    SCARE = "scare"
    ANGRY = "angry"
    MUSIC = "music"
    THINKING = "thinking"
    BORED = "bored"
    YAWN = "yawn"
    SLEEPY = "sleepy"
    SLEEP = "sleep"
    PETTED = "petted"
    DIZZY = "dizzy"

    ALL = tuple(LABELS)


class Activity:
    """Fia đang làm gì. Khuôn mặt dùng để thêm chuyển động lên trên cảm xúc."""
    NONE = "none"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"


class Touch:
    """Chủ chạm vào Fia bằng chuột thế nào."""
    STROKE = "stroke"
    POKE = "poke"
    SHAKE = "shake"
