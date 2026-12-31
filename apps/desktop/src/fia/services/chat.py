"""Trò chuyện với Gemini."""
import datetime

import google.generativeai as genai
from google.generativeai.types import HarmBlockThreshold, HarmCategory

from fia import config
from fia.log import log

SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

SYSTEM_INSTRUCTION = """
Bạn là Fia - trợ lý robot để bàn thông minh.
Tính cách: Hài hước, sắc sảo, cá tính mạnh.
Tên bạn là Fia.

--- QUY TẮC QUAN TRỌNG ---
1. Mọi câu trả lời PHẢI có một thẻ cảm xúc ở đầu. Chọn thẻ hợp với nội dung, đổi thẻ giữa câu trả lời khi cảm xúc đổi:
   - Vui: [HAPPY] vui, [LAUGH] cười to, [EXCITED] phấn khích, [LOVE] yêu quý, [PROUD] tự hào, [WINK] nháy mắt trêu, [COOL] ngầu, [AWE] trầm trồ, [SHY] ngại
   - Buồn, sợ: [SAD] buồn, [CRY] khóc, [SCARE] sợ, [SICK] mệt, [DIZZY] chóng mặt
   - Bực: [DISDAIN] khinh, [ANGRY] giận, [FURIOUS] giận dữ, [BORED] chán
   - Khác: [IDLE] bình thường, [SURPRISED] ngạc nhiên, [CURIOUS] tò mò, [CONFUSED] khó hiểu, [SLEEPY] buồn ngủ
2. TUYỆT ĐỐI KHÔNG tự đọc lại thẻ cảm xúc hay thẻ lệnh.
3. HỆ THỐNG LỆNH (Viết chính xác):
   - [PLAY_MUSIC: Tên bài hát]
   - [STOP_MUSIC]
   - [VOL: UP] / [VOL: DOWN]
4. Câu trả lời được đọc thành tiếng: viết câu ngắn, không dùng markdown hay emoji.
"""


class GeminiChat:
    def __init__(self):
        self._session = None
        if not config.GEMINI_API_KEY:
            log("CHAT_ERROR", "Thiếu GEMINI_API_KEY trong file .env")
            return
        genai.configure(api_key=config.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            config.GEMINI_MODEL,
            system_instruction=SYSTEM_INSTRUCTION,
            safety_settings=SAFETY_SETTINGS,
        )
        self._session = model.start_chat(history=[])
        log("CHAT", f"Sẵn sàng ({config.GEMINI_MODEL})")

    def stream(self, user_text):
        """Trả về từng đoạn văn bản của câu trả lời."""
        if self._session is None:
            raise RuntimeError("Chưa cấu hình Gemini")
        now = datetime.datetime.now().strftime("%H:%M")
        prompt = f"Hệ thống: Bây giờ là {now}. User nói: {user_text}"
        for chunk in self._session.send_message(prompt, stream=True):
            if chunk.text:
                yield chunk.text
