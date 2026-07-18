from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Intent:
    name: str
    entities: dict[str, str] = field(default_factory=dict)


class IntentRouter:
    """Small deterministic router for the MVP; an LLM can replace it later."""

    @staticmethod
    def _text_after_marker(text: str, normalized: str, marker: str) -> str:
        return text.strip()[normalized.index(marker) + len(marker) :].strip()

    @staticmethod
    def _duration_seconds(text: str) -> int | None:
        match = re.search(r"(\d+)\s*(วินาที|นาที|ชั่วโมง|ชม\.?|seconds?|minutes?|hours?)", text)
        if not match:
            return None
        value = int(match.group(1))
        unit = match.group(2)
        if unit.startswith(("ชั่วโมง", "ชม", "hour")):
            return value * 3600
        if unit.startswith(("นาที", "minute")):
            return value * 60
        return value

    @staticmethod
    def _seconds_until_time(text: str) -> int | None:
        now = datetime.now(ZoneInfo("Asia/Bangkok"))
        thai_numbers = {"หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9, "สิบ": 10, "สิบเอ็ด": 11}
        hour = minute = None
        clock = re.search(r"(?:เวลา|ตอน)?\s*(\d{1,2})[:.](\d{2})", text)
        if clock:
            hour, minute = int(clock.group(1)), int(clock.group(2))
        else:
            word = next((value for name, value in thai_numbers.items() if name in text), None)
            number = re.search(r"(\d{1,2})", text)
            value = int(number.group(1)) if number else word
            if "เที่ยงคืน" in text:
                hour, minute = 0, 0
            elif "เที่ยง" in text:
                hour, minute = 12, 0
            elif value is not None:
                if "บ่าย" in text and value < 12:
                    hour = value + 12
                elif "ทุ่ม" in text:
                    hour = value + 18 if value <= 5 else value
                elif "เย็น" in text and value < 12:
                    hour = value + 12
                else:
                    hour = value
                minute = 0
        if hour is None or minute is None or hour > 23 or minute > 59:
            return None
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return max(1, round((target - now).total_seconds()))

    def route(self, text: str) -> Intent:
        normalized = text.lower().strip()
        if any(term in normalized for term in ("ยกเลิกตัวจับเวลา", "ยกเลิกนับถอยหลัง", "cancel timer")):
            return Intent("cancel_timer")
        if any(term in normalized for term in ("เหลือเวลา", "ตัวจับเวลาอะไร", "ดูตัวจับเวลา", "list timer")):
            return Intent("list_timers")
        if any(term in normalized for term in ("ตั้งเวลา", "นับถอยหลัง", "จับเวลา", "set timer")):
            seconds = self._duration_seconds(normalized)
            label_match = re.search(r"(?:ชื่อ|สำหรับ)\s+(.+)$", text, re.IGNORECASE)
            label = label_match.group(1).strip() if label_match else "ตัวจับเวลา"
            return Intent("set_timer", {"seconds": str(seconds or 0), "label": label})
        if normalized.startswith(("เตือน", "ตั้งเตือน", "ตั้งนาฬิกาปลุก", "ตั้งปลุก", "ปลุก")):
            seconds = self._duration_seconds(normalized) or self._seconds_until_time(normalized)
            label = re.sub(r"^(ตั้ง)?(เตือน|นาฬิกาปลุก|ปลุก)\s*", "", text.strip()).strip()
            label = re.sub(
                r"\s*(?:ในอีก|อีก)?\s*\d+\s*(?:วินาที|นาที|ชั่วโมง|ชม\.?|seconds?|minutes?|hours?)\s*$",
                "",
                label,
                flags=re.IGNORECASE,
            ).strip()
            return Intent("set_reminder", {"seconds": str(seconds or 0), "label": label or "การแจ้งเตือน"})
        if any(term in normalized for term in ("กี่โมง", "ตอนนี้เวลา", "current time")):
            return Intent("get_current_time")
        if any(
            term in normalized
            for term in ("ใช้ os", "os ไหน", "os อะไร", "ระบบปฏิบัติการ", "system status")
        ):
            return Intent("get_system_status")
        if any(
            term in normalized
            for term in (
                "มีแอพอะไร",
                "มีแอปอะไร",
                "แอพอะไรบ้าง",
                "แอปอะไรบ้าง",
                "โปรแกรมอะไรบ้าง",
                "เปิดอะไรได้บ้าง",
                "เปิดแอพไหนได้บ้าง",
                "เปิดแอปไหนได้บ้าง",
                "ทำอะไรได้บ้าง",
                "ความสามารถอะไรบ้าง",
            )
        ):
            return Intent("list_applications")
        if any(term in normalized for term in ("สถานะเครื่อง", "แบตเตอรี่", "cpu", "พื้นที่ดิสก์", "หน่วยความจำ", "wifi", "wi-fi")):
            return Intent("system_details")
        if any(term in normalized for term in ("สรุป pdf", "อ่าน pdf", "ถามเอกสาร", "ผู้ช่วยเอกสาร")):
            return Intent("document_assistant")
        if any(term in normalized for term in ("เปิดกล้อง", "ถ่ายรูป", "กล้องเห็นอะไร", "วิเคราะห์ภาพ", "อ่านภาพ", "ตรวจวัตถุ")):
            return Intent("camera_assistant")
        if any(term in normalized for term in ("หยุดเพลง", "พักเพลง", "pause music")):
            return Intent("music_control", {"action": "stop", "volume": ""})
        if any(term in normalized for term in ("เพลงถัดไป", "ข้ามเพลง", "next song")):
            return Intent("music_control", {"action": "next", "volume": ""})
        if any(term in normalized for term in ("เพลงก่อนหน้า", "ย้อนเพลง", "previous song")):
            return Intent("music_control", {"action": "previous", "volume": ""})
        volume = re.search(r"(?:ปรับเสียง|ระดับเสียง|volume)\s*(\d{1,3})", normalized)
        if volume:
            return Intent("music_control", {"action": "volume", "volume": volume.group(1)})
        if any(term in normalized for term in ("เล่นเพลงต่อ", "เล่นต่อ", "play pause")):
            return Intent("music_control", {"action": "play_pause", "volume": ""})
        if any(term in normalized for term in ("ปฏิทินวันนี้", "ตารางวันนี้", "กำหนดการวันนี้")):
            return Intent("calendar_today")
        for marker in ("เพิ่มสิ่งที่ต้องทำ", "เพิ่ม todo", "เพิ่ม to-do", "เพิ่มรายการ"):
            if marker in normalized:
                return Intent("create_todo", {"title": self._text_after_marker(text, normalized, marker)})
        email = re.search(r"(?:ร่างอีเมล|เขียนอีเมล)\s*(?:ถึง)?\s*([^\s]+@[^\s]+)(?:\s+เรื่อง\s+(.+))?", text, re.IGNORECASE)
        if email:
            return Intent("draft_email", {"recipient": email.group(1), "subject": email.group(2) or ""})
        move_file = re.search(r"ย้ายไฟล์\s+(.+?)\s+ไป(?:ที่)?\s+(Desktop|Documents|Downloads|เดสก์ท็อป|เอกสาร|ดาวน์โหลด)$", text, re.IGNORECASE)
        if move_file:
            return Intent("move_file", {"query": move_file.group(1).strip(), "destination": move_file.group(2)})
        organize = re.search(
            r"จัดหมวด(?:หมู่)?ไฟล์(?:ใน)?\s*(Downloads|Desktop|JARVIS Files|ดาวน์โหลด|เดสก์ท็อป)?",
            text,
            re.IGNORECASE,
        )
        if organize:
            return Intent("organize_files", {"location": organize.group(1) or "Downloads"})
        for marker in ("ค้นหาไฟล์", "หาไฟล์"):
            if marker in normalized:
                return Intent("search_files", {"query": self._text_after_marker(text, normalized, marker)})
        if "เปิดไฟล์" in normalized:
            return Intent("open_file", {"query": self._text_after_marker(text, normalized, "เปิดไฟล์")})
        create_file = re.search(
            r"สร้างไฟล์\s+(\S+)(?:\s+(?:เนื้อหา|เขียนว่า)\s+(.+))?$", text, re.IGNORECASE
        )
        if create_file:
            return Intent(
                "create_file",
                {"filename": create_file.group(1), "content": create_file.group(2) or ""},
            )
        for marker in ("เปิดเพลง", "เล่นเพลง", "open music", "play music"):
            if marker in normalized:
                query = self._text_after_marker(text, normalized, marker)
                for suffix in ("ให้หน่อย", "หน่อย", "ให้ที"):
                    if query.endswith(suffix):
                        query = query[: -len(suffix)].strip()
                return Intent("play_music", {"query": query})
        for marker in ("เปิดเว็บไซต์", "เปิดเว็บ", "open website", "open web", "ไปที่เว็บ"):
            if marker in normalized:
                return Intent(
                    "open_website",
                    {"url": self._text_after_marker(text, normalized, marker)},
                )
        if "youtube" in normalized or "ยูทูบ" in normalized:
            return Intent("open_website", {"url": "youtube"})
        for website in ("facebook", "instagram", "spotify", "github", "netflix"):
            if normalized in {f"เปิด {website}", f"เปิด{website}"}:
                return Intent("open_website", {"url": website})
        if "google" in normalized or "กูเกิล" in normalized:
            query = normalized
            for prefix in ("ค้นหา google", "ค้นหากูเกิล", "ค้นหา", "google"):
                query = query.replace(prefix, "").strip()
            return Intent("search_web", {"query": query or ""})
        for marker in ("ค้นหาข้อมูลเรื่อง", "ค้นหาเรื่อง", "ค้นหาข้อมูล"):
            if marker in normalized:
                return Intent("search_web", {"query": self._text_after_marker(text, normalized, marker)})
        if normalized.startswith("ค้นหา "):
            return Intent("search_web", {"query": text.strip()[len("ค้นหา ") :].strip()})
        if "notepad" in normalized or "โน้ตแพด" in normalized:
            return Intent("open_application", {"app": "notepad"})
        if "calculator" in normalized or "เครื่องคิดเลข" in normalized:
            return Intent("open_application", {"app": "calculator"})
        if "visual studio code" in normalized or "vs code" in normalized or "vscode" in normalized:
            return Intent("open_application", {"app": "visual_studio_code"})
        if any(term in normalized for term in ("photos", "photo", "แอพรูปภาพ", "แอปรูปภาพ", "รูปภาพ")):
            return Intent("open_application", {"app": "photos"})
        for marker in ("เปิดแอป", "เปิด แอป", "เปิดแอพ", "เปิด แอพ", "เปิดโปรแกรม", "เปิด โปรแกรม", "open app"):
            if marker in normalized:
                return Intent(
                    "open_application",
                    {"app": self._text_after_marker(text, normalized, marker)},
                )
        if normalized.startswith("เปิด "):
            target = text.strip()[len("เปิด ") :].strip()
            if target.startswith(("http://", "https://", "www.")) or "." in target:
                return Intent("open_website", {"url": target})
            return Intent("open_application", {"app": target})
        if normalized.startswith(("เปิด", "ปิด", "ค้นหา", "ลบ", "สร้าง", "ส่ง")):
            return Intent("unsupported_action")
        return Intent("general_chat")
