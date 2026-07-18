from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

from apps.backend.services.timers import timer_store


SEARCH_ROOTS = tuple(
    path
    for path in (Path.home() / "Desktop", Path.home() / "Documents", Path.home() / "Downloads")
    if path.exists()
)
CREATED_FILES_DIR = Path.home() / "Desktop" / "JARVIS Files"


def _run_osascript(script: str, *arguments: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["osascript", "-e", script, *arguments],
            check=True,
            capture_output=True,
            text=True,
            timeout=15,
            shell=False,
        )
    except subprocess.TimeoutExpired as error:
        raise ValueError("แอป macOS ไม่ตอบกลับภายในเวลาที่กำหนด") from error
    except subprocess.CalledProcessError as error:
        raise ValueError(
            "macOS ไม่อนุญาตคำสั่งนี้ โปรดเปิด System Settings > Privacy & Security > Automation "
            "แล้วอนุญาตให้ Terminal หรือแอป JARVIS ควบคุมแอปที่เกี่ยวข้อง"
        ) from error


def _format_duration(seconds: int) -> str:
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    parts = []
    if hours:
        parts.append(f"{hours} ชั่วโมง")
    if minutes:
        parts.append(f"{minutes} นาที")
    if seconds:
        parts.append(f"{seconds} วินาที")
    return " ".join(parts) or "0 วินาที"


def set_timer(seconds: str, label: str = "ตัวจับเวลา") -> str:
    duration = int(seconds)
    timer_store.create(duration, label, "timer")
    return f"ตั้งเวลานับถอยหลัง {_format_duration(duration)} ให้แล้วครับ"


def set_reminder(seconds: str, label: str) -> str:
    duration = int(seconds)
    timer_store.create(duration, label, "reminder")
    return f"ตั้งเตือน “{label}” ในอีก {_format_duration(duration)} ให้แล้วครับ"


def list_timers() -> str:
    active = [entry for entry in timer_store.list() if not entry["cancelled"] and not entry["completed"]]
    if not active:
        return "ตอนนี้ไม่มีตัวจับเวลาหรือการแจ้งเตือนที่กำลังทำงานครับ"
    return f"ตอนนี้มีตัวจับเวลาและการแจ้งเตือนที่กำลังทำงาน {len(active)} รายการครับ"


def cancel_timer() -> str:
    entry = timer_store.cancel_latest()
    return f"ยกเลิก {entry.label} ให้แล้วครับ"


def system_details() -> str:
    import psutil

    cpu = round(psutil.cpu_percent(interval=0.1))
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home())
    battery = psutil.sensors_battery()
    battery_text = f" แบตเตอรี่ {round(battery.percent)}%" if battery else ""
    return (
        f"CPU {cpu}% หน่วยความจำ {round(memory.percent)}% "
        f"พื้นที่ดิสก์ใช้ไป {round(disk.percent)}%{battery_text} ครับ"
    )


def system_details_data() -> dict:
    import psutil

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home())
    battery = psutil.sensors_battery()
    interfaces = [name for name, stats in psutil.net_if_stats().items() if stats.isup]
    wifi_name = None
    if platform.system() == "Darwin":
        try:
            result = subprocess.run(
                ["networksetup", "-getairportnetwork", "en0"],
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                shell=False,
            )
            if ":" in result.stdout:
                wifi_name = result.stdout.split(":", 1)[1].strip() or None
        except (OSError, subprocess.SubprocessError):
            pass
    return {
        "cpu_percent": round(psutil.cpu_percent(interval=0.1)),
        "memory_percent": round(memory.percent),
        "disk_percent": round(disk.percent),
        "disk_free_gb": round(disk.free / (1024**3), 1),
        "battery_percent": round(battery.percent) if battery else None,
        "power_plugged": battery.power_plugged if battery else None,
        "network_interfaces": interfaces,
        "wifi_name": wifi_name,
        "platform": platform.platform(),
    }


def search_files_data(query: str, limit: int = 80) -> list[dict]:
    needle = query.casefold().strip()
    if not needle:
        raise ValueError("โปรดระบุชื่อไฟล์ที่ต้องการค้นหา")
    results = []
    for root in SEARCH_ROOTS:
        try:
            for path in root.rglob("*"):
                if needle in path.name.casefold():
                    results.append({"name": path.name, "path": str(path), "is_directory": path.is_dir()})
                    if len(results) >= limit:
                        return results
        except (OSError, PermissionError):
            continue
    return results


def search_files(query: str) -> str:
    results = search_files_data(query)
    return f"พบไฟล์หรือโฟลเดอร์ที่ตรงกับ “{query}” {len(results)} รายการครับ"


def _resolve_file(query: str) -> Path:
    matches = search_files_data(query, 12)
    if not matches:
        raise ValueError(f"ไม่พบไฟล์ชื่อ {query}")
    exact = [item for item in matches if item["name"].casefold() == query.casefold()]
    choices = exact or matches
    if len(choices) > 1:
        names = ", ".join(item["name"] for item in choices[:5])
        raise ValueError(f"พบหลายไฟล์ที่คล้ายกัน: {names}")
    return Path(choices[0]["path"])


def open_file(query: str) -> str:
    path = _resolve_file(query)
    if platform.system() == "Darwin":
        subprocess.run(["open", str(path)], check=True, shell=False)
    elif os.name == "nt":
        os.startfile(str(path))  # type: ignore[attr-defined]
    else:
        raise ValueError("ยังไม่รองรับการเปิดไฟล์บนระบบนี้")
    return f"เปิด {path.name} ให้แล้วครับ"


def create_file(filename: str, content: str = "") -> str:
    safe_name = Path(filename).name.strip()
    if not safe_name or safe_name in {".", ".."}:
        raise ValueError("ชื่อไฟล์ไม่ถูกต้อง")
    if "." not in safe_name:
        safe_name += ".txt"
    CREATED_FILES_DIR.mkdir(parents=True, exist_ok=True)
    path = CREATED_FILES_DIR / safe_name
    if path.exists():
        raise ValueError("มีไฟล์ชื่อนี้อยู่แล้ว")
    path.write_text(content, encoding="utf-8")
    return f"สร้างไฟล์ {safe_name} ในโฟลเดอร์ JARVIS Files ให้แล้วครับ"


def move_file(query: str, destination: str) -> str:
    source = _resolve_file(query)
    destination_map = {
        "desktop": Path.home() / "Desktop",
        "documents": Path.home() / "Documents",
        "downloads": Path.home() / "Downloads",
        "เดสก์ท็อป": Path.home() / "Desktop",
        "เอกสาร": Path.home() / "Documents",
        "ดาวน์โหลด": Path.home() / "Downloads",
    }
    target_dir = destination_map.get(destination.casefold())
    if not target_dir:
        raise ValueError("ย้ายไฟล์ได้เฉพาะ Desktop, Documents หรือ Downloads")
    target = target_dir / source.name
    if target.exists():
        raise ValueError("ปลายทางมีไฟล์ชื่อนี้อยู่แล้ว")
    shutil.move(str(source), str(target))
    return f"ย้าย {source.name} ไป {target_dir.name} ให้แล้วครับ"


def organize_files(location: str = "Downloads") -> str:
    location_map = {
        "desktop": Path.home() / "Desktop",
        "downloads": Path.home() / "Downloads",
        "jarvis files": CREATED_FILES_DIR,
        "เดสก์ท็อป": Path.home() / "Desktop",
        "ดาวน์โหลด": Path.home() / "Downloads",
    }
    root = location_map.get(location.casefold())
    if not root or not root.is_dir():
        raise ValueError("จัดหมวดได้เฉพาะ Downloads, Desktop หรือ JARVIS Files")
    categories = {
        "รูปภาพ": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic"},
        "เอกสาร": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".pages"},
        "ตาราง": {".xls", ".xlsx", ".csv", ".numbers"},
        "วิดีโอ": {".mp4", ".mov", ".mkv", ".avi"},
        "เสียง": {".mp3", ".wav", ".m4a", ".aac", ".flac"},
        "ไฟล์บีบอัด": {".zip", ".rar", ".7z", ".tar", ".gz"},
    }
    moved = 0
    for source in list(root.iterdir()):
        if not source.is_file() or source.name.startswith("."):
            continue
        category = next(
            (name for name, extensions in categories.items() if source.suffix.casefold() in extensions),
            "อื่นๆ",
        )
        target_dir = root / category
        target = target_dir / source.name
        if target.exists():
            continue
        target_dir.mkdir(exist_ok=True)
        shutil.move(str(source), str(target))
        moved += 1
    return f"จัดหมวดไฟล์ใน {root.name} แล้ว {moved} ไฟล์ครับ"


def music_control(action: str, volume: str = "") -> str:
    if platform.system() != "Darwin":
        raise ValueError("การควบคุมเพลงเวอร์ชันนี้รองรับ macOS")
    scripts = {
        "play_pause": 'tell application "Music" to playpause',
        "next": 'tell application "Music" to next track',
        "previous": 'tell application "Music" to previous track',
        "stop": 'tell application "Music" to pause',
    }
    if action == "volume":
        level = max(0, min(100, int(volume)))
        script = f"set volume output volume {level}"
        message = f"ปรับเสียงเป็น {level}% แล้วครับ"
    else:
        script = scripts.get(action)
        if not script:
            raise ValueError("คำสั่งควบคุมเพลงไม่ถูกต้อง")
        message = {"play_pause": "เล่นหรือหยุดเพลงแล้วครับ", "next": "ข้ามเพลงแล้วครับ", "previous": "ย้อนเพลงแล้วครับ", "stop": "หยุดเพลงแล้วครับ"}[action]
    _run_osascript(script)
    return message


def calendar_today() -> str:
    if platform.system() != "Darwin":
        raise ValueError("การอ่านปฏิทินเวอร์ชันนี้รองรับ macOS")
    script = '''tell application "Calendar"
set todayStart to current date
set time of todayStart to 0
set tomorrowStart to todayStart + days
set output to ""
repeat with cal in calendars
repeat with ev in every event of cal
set eventStart to start date of ev
if eventStart is greater than or equal to todayStart and eventStart is less than tomorrowStart then
set output to output & summary of ev & " — " & (start date of ev as string) & linefeed
end if
end repeat
end repeat
return output
end tell'''
    result = _run_osascript(script)
    events = result.stdout.strip()
    return f"กำหนดการวันนี้:\n{events}" if events else "วันนี้ไม่มีกิจกรรมในปฏิทินครับ"


def create_todo(title: str) -> str:
    if platform.system() != "Darwin":
        raise ValueError("การสร้าง To-do เวอร์ชันนี้รองรับ macOS")
    script = 'on run argv\ntell application "Reminders" to make new reminder with properties {name:item 1 of argv}\nend run'
    _run_osascript(script, title)
    return f"เพิ่ม To-do “{title}” ใน Reminders ให้แล้วครับ"


def draft_email(recipient: str, subject: str = "") -> str:
    if "@" not in recipient:
        raise ValueError("อีเมลผู้รับไม่ถูกต้อง")
    import webbrowser

    url = f"mailto:{quote(recipient)}?subject={quote(subject)}"
    webbrowser.open(url, new=1)
    return f"เปิดหน้าร่างอีเมลถึง {recipient} ให้แล้วครับ ยังไม่ได้ส่งอีเมล"


def document_assistant() -> str:
    return "เปิดผู้ช่วยเอกสารแล้วครับ อัปโหลด PDF เพื่อสรุปหรือถามคำถามได้เลย"


def camera_assistant() -> str:
    return "เปิดกล้องแล้วครับ คุณสามารถถ่ายภาพและให้ AI วิเคราะห์ได้"
