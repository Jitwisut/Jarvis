from __future__ import annotations

import subprocess
from typing import Any

from apps.backend.core.events import events
from apps.backend.core.logging import CommandLogStore
from apps.backend.jarvis.intent_router import IntentRouter
from apps.backend.jarvis.permissions import PermissionChecker
from apps.backend.jarvis.tool_registry import ToolRegistry
from apps.backend.providers.llm import LLMProvider


class Assistant:
    def __init__(self, logs: CommandLogStore, permissions: PermissionChecker) -> None:
        self.logs = logs
        self.permissions = permissions
        self.router = IntentRouter()
        self.registry = ToolRegistry()
        self.llm = LLMProvider()

    async def process(self, text: str) -> dict[str, Any]:
        await events.publish({"type": "state", "state": "THINKING", "message": "กำลังคิด..."})
        intent = self.router.route(text)
        if intent.name == "unsupported_action":
            reply = (
                "ผมยังไม่มี Tool ที่อนุญาตสำหรับคำสั่งนี้ จึงยังไม่ได้ดำเนินการครับ "
                "โปรดลองใช้แอปหรือคำสั่งที่รองรับ"
            )
            self.logs.add(text, intent.name, None, "rejected", reply)
            await events.publish({"type": "state", "state": "ERROR", "message": "คำสั่งยังไม่รองรับ"})
            return {"reply": reply, "intent": intent.name, "error": True}
        if intent.name == "general_chat":
            try:
                answer = self.llm.answer(text)
                self.logs.add(text, intent.name, None, "success", answer)
                await events.publish(
                    {"type": "state", "state": "SPEAKING", "message": "กำลังตอบ..."}
                )
                return {"reply": answer, "intent": intent.name, "tool": None}
            except Exception:
                detail = "ไม่สามารถเชื่อมต่อ Gemini ได้ กรุณาตรวจ GEMINI_API_KEY และการเชื่อมต่ออินเทอร์เน็ต"
                self.logs.add(text, intent.name, None, "error", detail)
                await events.publish({"type": "state", "state": "ERROR", "message": detail})
                return {"reply": detail, "intent": intent.name, "error": True}

        tool = self.registry.get(intent.name)
        if tool.risk_level in {"medium", "high"}:
            pending = self.permissions.request(tool.name, intent.entities)
            return {
                "reply": "คำสั่งนี้ต้องได้รับการยืนยันก่อนดำเนินการครับ",
                "intent": intent.name,
                "confirmation": {"token": pending.token, "expires_in": 30},
            }
        return await self._execute(text, intent.name, tool.name, intent.entities)

    async def confirm(self, token: str) -> dict[str, Any]:
        pending = self.permissions.consume(token)
        if not pending:
            return {"reply": "คำขอยืนยันหมดอายุหรือไม่ถูกต้องครับ", "error": True}
        return await self._execute(
            "ยืนยันคำสั่ง", pending.tool_name, pending.tool_name, pending.arguments
        )

    async def _execute(
        self, text: str, intent_name: str, tool_name: str, arguments: dict[str, str]
    ) -> dict[str, Any]:
        await events.publish(
            {"type": "state", "state": "EXECUTING_TOOL", "message": "กำลังดำเนินการ..."}
        )
        try:
            reply = self.registry.get(tool_name).handler(**arguments)
            self.logs.add(text, intent_name, tool_name, "success", reply)
            await events.publish({"type": "state", "state": "SPEAKING", "message": "สำเร็จ"})
            return {
                "reply": reply,
                "intent": intent_name,
                "tool": tool_name,
                "entities": arguments,
            }
        except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
            detail = str(error)
            self.logs.add(text, intent_name, tool_name, "error", detail)
            await events.publish({"type": "state", "state": "ERROR", "message": detail})
            return {"reply": f"ขออภัยครับ {detail}", "intent": intent_name, "error": True}


#ต้องมาทำต่อ