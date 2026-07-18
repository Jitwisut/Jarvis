from __future__ import annotations

import os
import platform
import plistlib
import subprocess
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus, urlparse
from zoneinfo import ZoneInfo

from apps.backend.core.config import settings


KNOWN_WEBSITES = {
    "youtube": "https://www.youtube.com",
    "ยูทูบ": "https://www.youtube.com",
    "google": "https://www.google.com",
    "กูเกิล": "https://www.google.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "spotify": "https://open.spotify.com",
    "github": "https://github.com",
    "netflix": "https://www.netflix.com",
}
MACOS_APPLICATION_ROOTS = (Path("/Applications"), Path.home() / "Applications")


def _normalise_name(value: str) -> str:
    return "".join(
        character for character in unicodedata.normalize("NFKC", value).casefold() if character.isalnum()
    )


def _application_display_name(application: Path) -> str:
    info_path = application / "Contents" / "Info.plist"
    try:
        with info_path.open("rb") as info_file:
            info = plistlib.load(info_file)
        return info.get("CFBundleDisplayName") or info.get("CFBundleName") or application.stem
    except (OSError, plistlib.InvalidFileException):
        return application.stem


def _macos_application_catalog() -> list[tuple[Path, str, set[str]]]:
    applications: list[tuple[Path, str, set[str]]] = []
    for root in MACOS_APPLICATION_ROOTS:
        if not root.exists():
            continue
        for application in root.rglob("*.app"):
            if any(parent.suffix == ".app" for parent in application.parents):
                continue
            display_name = _application_display_name(application)
            names = {_normalise_name(application.stem), _normalise_name(display_name)}
            applications.append((application, display_name, names))
    return applications


def list_available_applications() -> list[str]:
    if platform.system() == "Darwin":
        return sorted({display_name for _, display_name, _ in _macos_application_catalog()}, key=str.casefold)
    if os.name == "nt":
        return sorted(settings.allowed_apps)
    return []


def list_applications() -> str:
    applications = list_available_applications()
    if not applications:
        return "ยังไม่พบรายการแอปที่สามารถแสดงได้บนระบบนี้ครับ"
    return f"พบแอปที่ติดตั้งอยู่ {len(applications)} แอปครับ กำลังแสดงรายการให้คุณ"


def _find_macos_application(requested_name: str) -> tuple[Path, str]:
    aliases = {
        "notepad": "textedit",
        "visualstudiocode": "visualstudiocode",
        "photos": "photos",
        "calculator": "calculator",
    }
    requested = _normalise_name(requested_name)
    requested = aliases.get(requested, requested)
    if not requested:
        raise ValueError("โปรดระบุชื่อแอปที่ต้องการเปิดครับ")

    applications = _macos_application_catalog()

    exact = [entry for entry in applications if requested in entry[2]]
    partial = [
        entry
        for entry in applications
        if any(requested in app_name or app_name in requested for app_name in entry[2])
    ]
    matches = exact or partial
    if not matches:
        raise ValueError(f"ไม่พบแอปชื่อ {requested_name} ใน Applications")
    if len(matches) > 1:
        choices = ", ".join(sorted({entry[1] for entry in matches})[:4])
        raise ValueError(f"พบหลายแอปที่คล้าย {requested_name}: {choices}")
    application, display_name, _ = matches[0]
    return application, display_name


def system_info() -> dict[str, str]:
    system = platform.system()
    labels = {"Darwin": "macOS", "Windows": "Windows", "Linux": "Linux"}
    version = platform.mac_ver()[0] if system == "Darwin" else platform.release()
    return {
        "name": labels.get(system, system or "Unknown OS"),
        "version": version or "Unknown version",
        "architecture": platform.machine() or "Unknown architecture",
    }


def get_system_status() -> str:
    info = system_info()
    return f"ตอนนี้คุณกำลังใช้ {info['name']} {info['version']} ({info['architecture']}) ครับ"


def get_current_time() -> str:
    now = datetime.now(ZoneInfo("Asia/Bangkok"))
    return f"ตอนนี้เวลา {now.strftime('%H:%M')} น."


def open_website(url: str) -> str:
    target = url.strip()
    if not target:
        raise ValueError("โปรดระบุชื่อหรือ URL ของเว็บไซต์ครับ")
    resolved_url = KNOWN_WEBSITES.get(target.casefold())
    if not resolved_url:
        if any(character.isspace() for character in target):
            resolved_url = f"https://www.google.com/search?q={quote_plus(target)}"
        else:
            if "://" in target:
                candidate = target
            elif "." in target or target.casefold() == "localhost":
                candidate = f"https://{target}"
            else:
                candidate = f"https://www.{target}.com"
            parsed = urlparse(candidate)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("URL เว็บไซต์ต้องเป็น http หรือ https ที่ถูกต้อง")
            resolved_url = candidate
    import webbrowser

    webbrowser.open(resolved_url, new=2)
    return f"เปิดเว็บไซต์ {target} ให้แล้วครับ"


def search_web(query: str) -> str:
    import webbrowser

    webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}", new=2)
    return f"กำลังค้นหา Google เรื่อง {query or 'ที่คุณขอ'} ครับ"


def play_music(query: str) -> str:
    """Open a YouTube results page for a user-provided song title."""
    if not query:
        raise ValueError("โปรดบอกชื่อเพลงที่ต้องการเปิดครับ")
    import webbrowser

    webbrowser.open(
        f"https://www.youtube.com/results?search_query={quote_plus(query)}", new=2
    )
    return f"กำลังเปิด YouTube ค้นหาเพลง {query} ครับ"


def open_application(app: str) -> str:
    """Open a discovered macOS app or an allowlisted Windows app without a shell."""
    windows_commands: dict[str, list[str]] = {
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "visual_studio_code": ["code"],
        "photos": ["explorer.exe", "ms-photos:"],
    }
    application_labels = {
        "notepad": "Notepad",
        "calculator": "Calculator",
        "visual_studio_code": "Visual Studio Code",
        "photos": "แอปรูปภาพ",
    }

    if os.name == "nt":
        if app not in settings.allowed_apps:
            raise ValueError("โปรแกรมนี้ไม่ได้อยู่ในรายการที่อนุญาตบน Windows")
        command = windows_commands.get(app)
        if not command:
            raise ValueError("ยังไม่รองรับการค้นหาแอปอัตโนมัติบน Windows")
        subprocess.Popen(command, shell=False)  # noqa: S603
        display_name = application_labels.get(app, app.replace("_", " "))
    elif platform.system() == "Darwin":
        application_path, display_name = _find_macos_application(app)
        subprocess.run(["open", str(application_path)], check=True, shell=False)  # noqa: S603
    else:
        raise ValueError(f"ยังไม่รองรับการเปิดโปรแกรมบน {system_info()['name']}")

    return f"เปิด {display_name} ให้แล้วครับ"
