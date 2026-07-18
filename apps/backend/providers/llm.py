from __future__ import annotations

from apps.backend.core.config import settings


class LLMProvider:
    def answer(self, text: str) -> str:
        if not settings.gemini_api_key:
            return (
                "ผมกำลังทำงานในโหมด Local Demo ครับ เพิ่ม GEMINI_API_KEY ในไฟล์ .env "
                "เพื่อเปิดใช้การสนทนาด้วย AI ได้เต็มรูปแบบ"
            )

        # Imported only when configured, so basic local tools do not need the SDK at runtime.
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are JARVIS, a concise and helpful Thai desktop assistant. "
                    "Answer questions only. Never claim that you opened an app, changed a device, "
                    "or completed any computer action: the host application performs those actions "
                    "through separate verified tools."
                )
            ),
        )
        if not response.text:
            raise RuntimeError("Gemini ไม่ได้ส่งข้อความตอบกลับ")
        return response.text

    def analyze_image(self, image: bytes, prompt: str, mime_type: str = "image/jpeg") -> str:
        if not settings.gemini_api_key:
            raise RuntimeError("ต้องตั้งค่า GEMINI_API_KEY ก่อนวิเคราะห์ภาพ")
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=[prompt, types.Part.from_bytes(data=image, mime_type=mime_type)],
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are JARVIS vision. Describe only visible evidence, answer in Thai, "
                    "and clearly state uncertainty. Do not identify people."
                )
            ),
        )
        if not response.text:
            raise RuntimeError("Gemini ไม่ได้ส่งผลวิเคราะห์ภาพ")
        return response.text
