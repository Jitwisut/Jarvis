from __future__ import annotations

import asyncio
import base64
import binascii
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from apps.backend.core.config import RESOURCE_ROOT, settings
from apps.backend.core.events import events
from apps.backend.core.logging import CommandLogStore
from apps.backend.jarvis.assistant import Assistant
from apps.backend.jarvis.permissions import PermissionChecker
from apps.backend.providers.llm import LLMProvider
from apps.backend.services.documents import DocumentStore
from apps.backend.services.timers import timer_store
from apps.backend.tools.assistant_tools import search_files_data, system_details_data
from apps.backend.tools.system_tools import available_capabilities, list_available_applications, system_info

logs = CommandLogStore(settings.data_dir / "jarvis.db")
assistant = Assistant(logs, PermissionChecker(settings.confirmation_ttl_seconds))
document_store = DocumentStore(settings.data_dir / "documents")
vision_provider = LLMProvider()
STATIC_DIR = RESOURCE_ROOT / "apps" / "backend" / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield


app = FastAPI(title="JARVIS AI Core", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2_000)


class ConfirmRequest(BaseModel):
    token: str = Field(min_length=10)


class TtsRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4_000)


class TimerAcknowledgeRequest(BaseModel):
    timer_id: str = Field(min_length=10)


class DocumentQuestionRequest(BaseModel):
    document_id: str = Field(min_length=10)
    question: str = Field(min_length=1, max_length=2_000)


class ImageAnalysisRequest(BaseModel):
    image_data: str = Field(min_length=20)
    prompt: str = Field(default="อธิบายสิ่งที่เห็นในภาพ และอ่านข้อความที่มองเห็น", max_length=2_000)


@app.get("/", include_in_schema=False)
async def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "mode": "gemini" if settings.gemini_api_key else "local-demo"}


@app.get("/api/system")
async def current_system() -> dict[str, str]:
    return system_info()


@app.get("/api/system/details")
async def detailed_system() -> dict:
    return await asyncio.to_thread(system_details_data)


@app.get("/api/applications")
async def applications() -> dict:
    available = list_available_applications()
    return {
        "count": len(available),
        "applications": available,
        "capabilities": available_capabilities(),
    }


@app.get("/api/timers")
async def timers() -> dict:
    entries = timer_store.list()
    return {"count": len(entries), "timers": entries}


@app.post("/api/timers/acknowledge")
async def acknowledge_timer(request: TimerAcknowledgeRequest) -> dict[str, bool]:
    timer_store.acknowledge(request.timer_id)
    return {"success": True}


@app.get("/api/files/search")
async def file_search(q: str = Query(min_length=1, max_length=200)) -> dict:
    results = await asyncio.to_thread(search_files_data, q)
    return {"count": len(results), "results": results}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    if file.content_type != "application/pdf" and not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="รองรับเฉพาะไฟล์ PDF")
    try:
        document = await asyncio.to_thread(
            document_store.add_pdf, file.filename or "document.pdf", await file.read()
        )
        summary = await asyncio.to_thread(document_store.summarize, document.id)
        return {
            "document_id": document.id,
            "name": document.name,
            "page_count": document.page_count,
            "summary": summary,
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="ไม่สามารถสรุปเอกสารได้") from error


@app.post("/api/documents/ask")
async def ask_document(request: DocumentQuestionRequest) -> dict[str, str]:
    try:
        answer = await asyncio.to_thread(
            document_store.ask, request.document_id, request.question
        )
        return {"answer": answer}
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="ไม่สามารถถามเอกสารได้") from error


@app.post("/api/vision/analyze")
async def analyze_image(request: ImageAnalysisRequest) -> dict[str, str]:
    encoded = request.image_data.split(",", 1)[-1]
    try:
        image = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise HTTPException(status_code=400, detail="ข้อมูลภาพไม่ถูกต้อง") from error
    if len(image) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="ภาพต้องมีขนาดไม่เกิน 8 MB")
    if image.startswith(b"\xff\xd8\xff"):
        mime_type = "image/jpeg"
    elif image.startswith(b"\x89PNG\r\n\x1a\n"):
        mime_type = "image/png"
    elif image.startswith(b"RIFF") and image[8:12] == b"WEBP":
        mime_type = "image/webp"
    else:
        raise HTTPException(status_code=400, detail="รองรับเฉพาะภาพ JPEG, PNG หรือ WebP")
    try:
        answer = await asyncio.to_thread(
            vision_provider.analyze_image, image, request.prompt, mime_type
        )
        return {"answer": answer}
    except Exception as error:
        raise HTTPException(status_code=502, detail="ไม่สามารถวิเคราะห์ภาพได้") from error


@app.post("/api/tts")
async def text_to_speech(request: TtsRequest, background_tasks: BackgroundTasks) -> FileResponse:
    """Generate a Thai male neural voice and delete the temporary audio after delivery."""
    try:
        import edge_tts

        audio_dir = settings.data_dir / "tts"
        audio_dir.mkdir(parents=True, exist_ok=True)
        audio_path = audio_dir / f"{uuid4().hex}.mp3"
        await edge_tts.Communicate(request.text, voice=settings.tts_voice).save(str(audio_path))
    except Exception as error:
        raise HTTPException(status_code=502, detail="ไม่สามารถสร้างเสียงตอบกลับได้") from error

    background_tasks.add_task(audio_path.unlink, missing_ok=True)
    return FileResponse(audio_path, media_type="audio/mpeg", filename="jarvis-response.mp3")


@app.post("/api/chat")
async def chat(request: ChatRequest) -> dict:
    return await assistant.process(request.text.strip())


@app.post("/api/confirm")
async def confirm(request: ConfirmRequest) -> dict:
    return await assistant.confirm(request.token)


@app.get("/api/logs")
async def recent_logs() -> list[dict]:
    return logs.recent()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    queue = events.subscribe()
    try:
        await websocket.send_json({"type": "state", "state": "IDLE", "message": "พร้อมช่วยเหลือครับ"})
        while True:
            event = await queue.get()
            await websocket.send_json(event)
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass
    finally:
        events.unsubscribe(queue)
