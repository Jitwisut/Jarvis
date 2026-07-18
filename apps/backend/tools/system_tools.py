from __future__ import annotations

import os
import platform
import plistlib
import shutil
import subprocess
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus, urlparse
from zoneinfo import ZoneInfo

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
WINDOWS_COMMANDS: dict[str, list[str]] = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "photos": ["explorer.exe", "ms-photos:"],
}
WINDOWS_APPLICATION_LABELS = {
    "notepad": "Notepad",
    "calculator": "Calculator",
    "photos": "Microsoft Photos",
}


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


def _windows_application_roots() -> tuple[Path, ...]:
    roots = []
    app_data = os.getenv("APPDATA")
    program_data = os.getenv("PROGRAMDATA")
    if app_data:
        roots.append(Path(app_data) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
    if program_data:
        roots.append(Path(program_data) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
    return tuple(dict.fromkeys(root for root in roots if root.exists()))


def _windows_application_catalog() -> list[tuple[Path, str, set[str]]]:
    applications: list[tuple[Path, str, set[str]]] = []
    ignored_prefixes = ("uninstall", "ถอนการติดตั้ง", "help", "readme")
    for root in _windows_application_roots():
        try:
            shortcuts = root.rglob("*.lnk")
            for shortcut in shortcuts:
                display_name = shortcut.stem.strip()
                if not display_name or display_name.casefold().startswith(ignored_prefixes):
                    continue
                applications.append(
                    (shortcut, display_name, {_normalise_name(display_name), _normalise_name(shortcut.stem)})
                )
        except (OSError, PermissionError):
            continue
    return applications


def list_available_applications() -> list[str]:
    if platform.system() == "Darwin":
        return sorted({display_name for _, display_name, _ in _macos_application_catalog()}, key=str.casefold)
    if os.name == "nt":
        discovered = {display_name for _, display_name, _ in _windows_application_catalog()}
        discovered.update(WINDOWS_APPLICATION_LABELS.values())
        if shutil.which("code"):
            discovered.add("Visual Studio Code")
        return sorted(discovered, key=str.casefold)
    return []


def available_capabilities() -> list[dict[str, str]]:
    capabilities = [
        {"title": "เปิดแอปในเครื่อง", "example": "เปิดแอป Spotify"},
        {"title": "เปิดเว็บไซต์และค้นข้อมูล", "example": "เปิด github.com / ค้นหา AI"},
        {"title": "ค้นหาเพลงบน YouTube", "example": "เปิดเพลง Golden Hour"},
        {"title": "ตั้งเวลาและแจ้งเตือน", "example": "ตั้งเวลา 10 นาที"},
        {"title": "ค้นหาและจัดการไฟล์", "example": "ค้นหาไฟล์ invoice"},
        {"title": "สรุปและถาม PDF", "example": "สรุป PDF"},
        {"title": "กล้อง อ่านข้อความ และตรวจวัตถุ", "example": "เปิดกล้อง"},
        {"title": "ตรวจสถานะเครื่อง", "example": "ดูสถานะเครื่อง"},
    ]
    if platform.system() == "Darwin":
        capabilities.extend(
            [
                {"title": "ควบคุม Music", "example": "เพลงถัดไป / ปรับเสียง 40"},
                {"title": "Calendar, Reminders และ Mail", "example": "ปฏิทินวันนี้"},
            ]
        )
    elif os.name == "nt":
        capabilities.append(
            {"title": "เปิดแอปจาก Windows Start Menu", "example": "เปิดแอป Calculator"}
        )
    return capabilities


def list_applications() -> str:
    applications = list_available_applications()
    if not applications:
        return "ยังไม่พบรายการแอปที่สามารถแสดงได้บนระบบนี้ครับ"
    return f"พบแอปที่เปิดได้ {len(applications)} แอปครับ กำลังแสดงทั้งแอปและความสามารถให้คุณ"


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


def _find_windows_application(requested_name: str) -> tuple[Path, str]:
    requested = _normalise_name(requested_name)
    if not requested:
        raise ValueError("โปรดระบุชื่อแอปที่ต้องการเปิดครับ")
    applications = _windows_application_catalog()
    exact = [entry for entry in applications if requested in entry[2]]
    partial = [
        entry
        for entry in applications
        if any(requested in app_name or app_name in requested for app_name in entry[2])
    ]
    matches = exact or partial
    if not matches:
        raise ValueError(f"ไม่พบแอปชื่อ {requested_name} ใน Windows Start Menu")
    if len(matches) > 1:
        choices = ", ".join(sorted({entry[1] for entry in matches})[:5])
        raise ValueError(f"พบหลายแอปที่คล้าย {requested_name}: {choices}")
    shortcut, display_name, _ = matches[0]
    return shortcut, display_name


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
    """Open an exact discovered application without passing user text to a shell."""

    if os.name == "nt":
        built_in_aliases = {
            "notepad": "notepad",
            "calculator": "calculator",
            "เครื่องคิดเลข": "calculator",
            "photos": "photos",
            "รูปภาพ": "photos",
        }
        normalised_app = _normalise_name(app)
        command_name = built_in_aliases.get(normalised_app)
        if command_name:
            subprocess.Popen(WINDOWS_COMMANDS[command_name], shell=False)  # noqa: S603
            display_name = WINDOWS_APPLICATION_LABELS[command_name]
        else:
            shortcut_aliases = {
                "vscode": "Visual Studio Code",
                "visualstudiocode": "Visual Studio Code",
            }
            requested_app = shortcut_aliases.get(normalised_app, app)
            try:
                shortcut, display_name = _find_windows_application(requested_app)
                os.startfile(str(shortcut))  # type: ignore[attr-defined]
            except ValueError:
                code_executable = shutil.which("code") if requested_app == "Visual Studio Code" else None
                if not code_executable:
                    raise
                subprocess.Popen([code_executable], shell=False)  # noqa: S603
                display_name = "Visual Studio Code"
    elif platform.system() == "Darwin":
        application_path, display_name = _find_macos_application(app)
        subprocess.run(["open", str(application_path)], check=True, shell=False)  # noqa: S603
    else:
        raise ValueError(f"ยังไม่รองรับการเปิดโปรแกรมบน {system_info()['name']}")

    return f"เปิด {display_name} ให้แล้วครับ"
