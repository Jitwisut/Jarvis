from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from apps.backend.providers.llm import LLMProvider


@dataclass
class LoadedDocument:
    id: str
    name: str
    path: Path
    text: str
    page_count: int


class DocumentStore:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)
        self.documents: dict[str, LoadedDocument] = {}
        self.llm = LLMProvider()

    def add_pdf(self, filename: str, content: bytes) -> LoadedDocument:
        from pypdf import PdfReader

        if len(content) > 20 * 1024 * 1024:
            raise ValueError("PDF ต้องมีขนาดไม่เกิน 20 MB")
        if not content.startswith(b"%PDF"):
            raise ValueError("ไฟล์นี้ไม่ใช่ PDF ที่ถูกต้อง")
        document_id = uuid4().hex
        path = self.directory / f"{document_id}.pdf"
        path.write_bytes(content)
        try:
            reader = PdfReader(path)
            if reader.is_encrypted:
                raise ValueError("PDF ที่มีรหัสผ่านยังไม่รองรับ")
            pages = [(page.extract_text() or "").strip() for page in reader.pages]
        except ValueError:
            path.unlink(missing_ok=True)
            raise
        except Exception as error:
            path.unlink(missing_ok=True)
            raise ValueError("ไม่สามารถอ่านโครงสร้าง PDF นี้ได้") from error
        text = "\n\n".join(page for page in pages if page)
        if not text:
            path.unlink(missing_ok=True)
            raise ValueError("ไม่พบข้อความที่อ่านได้ใน PDF นี้")
        document = LoadedDocument(document_id, Path(filename).name, path, text, len(reader.pages))
        self.documents[document_id] = document
        return document

    def summarize(self, document_id: str) -> str:
        document = self._get(document_id)
        prompt = (
            "สรุปเอกสารต่อไปนี้เป็นภาษาไทยแบบกระชับ แยกหัวข้อสำคัญ และห้ามแต่งข้อมูลเพิ่ม:\n\n"
            + document.text[:60_000]
        )
        return self.llm.answer(prompt)

    def ask(self, document_id: str, question: str) -> str:
        document = self._get(document_id)
        prompt = (
            "ตอบคำถามจากเนื้อหาเอกสารเท่านั้น หากไม่พบให้บอกว่าไม่พบข้อมูลในเอกสาร "
            f"คำถาม: {question}\n\nเอกสาร:\n{document.text[:60_000]}"
        )
        return self.llm.answer(prompt)

    def _get(self, document_id: str) -> LoadedDocument:
        document = self.documents.get(document_id)
        if not document:
            raise ValueError("ไม่พบเอกสารนี้ กรุณาอัปโหลดใหม่")
        return document
