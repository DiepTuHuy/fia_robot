import os
import re
import datetime
import config
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from assets.eye_state import EyeState
from utils import log
import time 

COMMAND_PATTERN = re.compile(r"\[(?:(?:PLAY_MUSIC|VOL|LOOP):.*|STOP_MUSIC(?::.*)?)\]", re.IGNORECASE)
MAX_TAG_LENGTH = 200

class Brain:
    def __init__(self):
        # Cấu hình Safety
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }

        self.system_instruction = self._get_system_instruction()

        try:
            if not hasattr(config, 'GEMINI_API_KEY') or not config.GEMINI_API_KEY:
                 raise ValueError("GEMINI_API_KEY missing")
            
            genai.configure(api_key=config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(
                'gemini-2.5-flash', 
                system_instruction=self.system_instruction,
                safety_settings=self.safety_settings
            ) 
            log("BRAIN", "Gemini Client OK!")
            self.is_client_ready = True
            self.chat_session = self.model.start_chat(history=[])
            
        except Exception as e:
            log("BRAIN_ERROR", f"Lỗi Init: {e}")
            self.model = None
            self.is_client_ready = False
            
        self.emotion_map = {
            "STATIC": EyeState.IDLE,
            "EXCITED": EyeState.HAPPY,
            "SAD": EyeState.SAD, 
            "ANGER": EyeState.ANGRY, 
            "DISDAIN": EyeState.DISDAIN 
        }
        
    def _get_system_instruction(self):
        return (
            """
            Bạn là Fia - trợ lý robot để bàn thông minh.
            Tính cách: Hài hước, sắc sảo, cá tính mạnh.
            Tên bạn là Fia.

            --- QUY TẮC QUAN TRỌNG ---
            1. Mọi câu trả lời PHẢI có thẻ cảm xúc ở đầu (VD: [EXCITED]).
            2. TUYỆT ĐỐI KHÔNG tự đọc lại thẻ cảm xúc hay thẻ lệnh.
            3. HỆ THỐNG LỆNH (Viết chính xác):
               - [PLAY_MUSIC: Tên bài hát]
               - [STOP_MUSIC]
               - [VOL: UP] / [VOL: DOWN]
            """        
        )

    def _get_current_time_info(self):
        now = datetime.datetime.now()
        return f"Hệ thống: Bây giờ là {now.strftime('%H:%M')}."

    def think_stream(self, user_text, is_audio=False):
        if not self.is_client_ready:
            yield "Lỗi kết nối AI.", EyeState.SAD
            return

        full_prompt = f"{self._get_current_time_info()} User nói: {user_text}"
        
        try:
            response = self.chat_session.send_message(full_prompt, stream=True)
            
            # Thẻ có thể bị cắt giữa hai chunk, nên phần "[..." chưa đóng
            # được giữ lại trong buffer để ghép với chunk sau.
            buffer = ""
            for chunk in response:
                if not chunk.text:
                    continue
                buffer += chunk.text

                while buffer:
                    start = buffer.find("[")
                    if start != 0:
                        # Phần lời nói đứng trước thẻ (hoặc toàn bộ nếu không có thẻ)
                        text = buffer if start == -1 else buffer[:start]
                        buffer = buffer[len(text):]
                        yield text, None
                        continue

                    end = buffer.find("]")
                    if end == -1:
                        if len(buffer) <= MAX_TAG_LENGTH:
                            break  # Chờ chunk sau
                        # Quá dài, không phải thẻ: coi "[" là văn bản thường
                        buffer = buffer[1:]
                        continue

                    tag = buffer[:end + 1]
                    buffer = buffer[end + 1:]
                    if COMMAND_PATTERN.fullmatch(tag):
                        yield tag, EyeState.HAPPY
                    else:
                        # Thẻ lạ bị bỏ qua để Fia không đọc thành tiếng
                        emotion = self.emotion_map.get(tag[1:-1].strip().upper())
                        if emotion:
                            yield "", emotion

        except Exception as e:
            log("BRAIN_ERROR", f"Lỗi Gemini: {e}")
            yield "Fia bị mất kết nối với não bộ...", EyeState.SAD