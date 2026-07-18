from __future__ import annotations

import base64
import tempfile
import time
import unittest
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from apps.backend import main
from apps.backend.jarvis.intent_router import IntentRouter
from apps.backend.jarvis.tool_registry import ToolRegistry
from apps.backend.services.timers import TimerStore
from apps.backend.tools import assistant_tools, system_tools


class IdCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []

    def handle_starttag(self, _tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.ids.extend(value for name, value in attrs if name == "id" and value)


class IntentRouterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.router = IntentRouter()

    def test_assistant_suite_intents(self) -> None:
        cases = {
            "ตั้งเวลา 10 นาที": "set_timer",
            "เตือนโทรหาลูกค้าตอนบ่ายสาม": "set_reminder",
            "ดูสถานะเครื่อง": "system_details",
            "ค้นหาไฟล์ invoice": "search_files",
            "สร้างไฟล์ note.txt เนื้อหา ทดสอบ": "create_file",
            "จัดหมวดไฟล์ใน Downloads": "organize_files",
            "สรุป PDF": "document_assistant",
            "เปิดกล้อง": "camera_assistant",
            "เพลงถัดไป": "music_control",
            "ปฏิทินวันนี้": "calendar_today",
            "เพิ่มสิ่งที่ต้องทำ ซื้อของ": "create_todo",
            "ร่างอีเมลถึง test@example.com เรื่อง ประชุม": "draft_email",
            "เปิด Facebook": "open_website",
            "ค้นหา generative ai": "search_web",
            "เปิดอะไรได้บ้าง": "list_applications",
            "ทำอะไรได้บ้าง": "list_applications",
        }
        for command, expected in cases.items():
            with self.subTest(command=command):
                self.assertEqual(self.router.route(command).name, expected)

    def test_mutating_file_and_productivity_tools_need_confirmation(self) -> None:
        registry = ToolRegistry()
        for name in ("create_file", "move_file", "organize_files", "create_todo", "draft_email"):
            with self.subTest(name=name):
                self.assertEqual(registry.get(name).risk_level, "medium")

    def test_timer_and_reminder_labels_from_popup_commands(self) -> None:
        timer = self.router.route("ตั้งเวลา 5 นาที ชื่อ ทำอาหาร")
        reminder = self.router.route("เตือน โทรหาลูกค้า ในอีก 10 นาที")
        self.assertEqual(timer.entities, {"seconds": "300", "label": "ทำอาหาร"})
        self.assertEqual(reminder.entities, {"seconds": "600", "label": "โทรหาลูกค้า"})


class WindowsApplicationTests(unittest.TestCase):
    def test_windows_start_menu_catalog_is_listed_and_searchable(self) -> None:
        catalog = [
            (Path("Spotify.lnk"), "Spotify", {"spotify"}),
            (Path("Discord.lnk"), "Discord", {"discord"}),
        ]
        with patch.object(system_tools, "_windows_application_catalog", return_value=catalog), patch.object(
            system_tools.os, "name", "nt"
        ), patch.object(system_tools.platform, "system", return_value="Windows"):
            applications = system_tools.list_available_applications()
            capabilities = system_tools.available_capabilities()
        self.assertIn("Spotify", applications)
        self.assertIn("Microsoft Photos", applications)
        self.assertTrue(any("Windows Start Menu" in item["title"] for item in capabilities))
        with patch.object(system_tools, "_windows_application_catalog", return_value=catalog):
            shortcut, display_name = system_tools._find_windows_application("Spotify")
        self.assertEqual(shortcut.name, "Spotify.lnk")
        self.assertEqual(display_name, "Spotify")

    def test_windows_discovered_shortcut_is_opened(self) -> None:
        catalog = [(Path("Spotify.lnk"), "Spotify", {"spotify"})]
        with patch.object(system_tools, "_windows_application_catalog", return_value=catalog), patch.object(
            system_tools.os, "name", "nt"
        ), patch.object(system_tools.os, "startfile", create=True) as startfile:
            answer = system_tools.open_application("Spotify")
        startfile.assert_called_once_with("Spotify.lnk")
        self.assertEqual(answer, "เปิด Spotify ให้แล้วครับ")


class TimerAndFileTests(unittest.TestCase):
    def test_timer_completes_and_acknowledges(self) -> None:
        store = TimerStore()
        entry = store.create(1, "ทดสอบ")
        entry.deadline = time.time() - 0.1
        self.assertTrue(store.list()[0]["completed"])
        store.acknowledge(entry.id)
        self.assertTrue(store.list()[0]["acknowledged"])

    def test_search_create_and_organize_files_in_temporary_area(self) -> None:
        with tempfile.TemporaryDirectory(dir="/private/tmp") as directory:
            root = Path(directory)
            (root / "quarterly-report.txt").write_text("test", encoding="utf-8")
            with patch.object(assistant_tools, "SEARCH_ROOTS", (root,)):
                results = assistant_tools.search_files_data("quarterly")
            self.assertEqual(results[0]["name"], "quarterly-report.txt")

            created = root / "created"
            with patch.object(assistant_tools, "CREATED_FILES_DIR", created):
                assistant_tools.create_file("note.txt", "hello")
                self.assertEqual((created / "note.txt").read_text(encoding="utf-8"), "hello")
                assistant_tools.organize_files("jarvis files")
                self.assertTrue((created / "เอกสาร" / "note.txt").exists())


class ApiAndUiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(main.app)

    def test_system_and_invalid_uploads(self) -> None:
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertIn("cpu_percent", self.client.get("/api/system/details").json())
        non_pdf = self.client.post(
            "/api/documents/upload", files={"file": ("note.txt", b"hello", "text/plain")}
        )
        self.assertEqual(non_pdf.status_code, 400)
        bad_image = self.client.post(
            "/api/vision/analyze", json={"image_data": "x" * 20, "prompt": "test"}
        )
        self.assertEqual(bad_image.status_code, 400)
        applications = self.client.get("/api/applications")
        self.assertEqual(applications.status_code, 200)
        self.assertIn("capabilities", applications.json())

    def test_document_and_vision_success_contracts(self) -> None:
        fake_document = SimpleNamespace(id="a" * 32, name="report.pdf", page_count=2)
        with patch.object(main.document_store, "add_pdf", return_value=fake_document), patch.object(
            main.document_store, "summarize", return_value="สรุปเอกสาร"
        ):
            uploaded = self.client.post(
                "/api/documents/upload",
                files={"file": ("report.pdf", b"%PDF-test", "application/pdf")},
            )
        self.assertEqual(uploaded.status_code, 200)
        self.assertEqual(uploaded.json()["summary"], "สรุปเอกสาร")

        png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
        encoded = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        with patch.object(main.vision_provider, "analyze_image", return_value="พบแก้วน้ำ"):
            vision = self.client.post(
                "/api/vision/analyze", json={"image_data": encoded, "prompt": "เห็นอะไร"}
            )
        self.assertEqual(vision.status_code, 200)
        self.assertEqual(vision.json()["answer"], "พบแก้วน้ำ")

    def test_ui_has_unique_ids_and_feature_dialogs(self) -> None:
        html = (main.STATIC_DIR / "index.html").read_text(encoding="utf-8")
        parser = IdCollector()
        parser.feed(html)
        self.assertEqual(len(parser.ids), len(set(parser.ids)))
        for dialog_id in (
            "timers-dialog",
            "system-dialog",
            "files-dialog",
            "document-dialog",
            "camera-dialog",
            "alarm-dialog",
            "security-dialog",
            "music-dialog",
        ):
            self.assertIn(dialog_id, parser.ids)
        for action in ("assistant", "history", "system", "network", "environment", "security"):
            self.assertIn(f'data-nav-action="{action}"', html)
        self.assertIn('class="core-mic-icon"', html)
        self.assertIn('aria-label="กดเพื่อพูดคำสั่งกับ JARVIS"', html)
        self.assertIn('id="music-search-form"', html)
        self.assertIn('id="timer-create-form"', html)
        self.assertIn('id="capabilities-list"', html)


if __name__ == "__main__":
    unittest.main()
