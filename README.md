# JARVIS

ผู้ช่วย AI สำหรับ Windows และ macOS ตาม `plan.md` ใช้ Gemini 2.5 Flash เป็นโมเดลสนทนาและวิเคราะห์ภาพ

## Included in this first build

- Desktop-style dashboard with Thai chat, activity states, logs, and optional browser voice input/output.
- FastAPI AI Core with Gemini 2.5, an intent router, tool registry, SQLite command log, and WebSocket status updates.
- เปิดแอปที่ตรวจพบใน macOS และ Windows, เว็บไซต์ใดก็ได้, ค้นเว็บ และค้นเพลงบน YouTube
- ปุ่ม `เปิดเพลง` มี popup ให้พิมพ์ชื่อเพลง และปุ่ม `ตั้งเวลา` มีแบบฟอร์มเลือกเวลา หน่วย ประเภท และชื่อเตือน
- คำสั่ง `เปิดอะไรได้บ้าง` หรือ `ทำอะไรได้บ้าง` แสดง popup รายชื่อแอปที่กดเปิดได้ พร้อมรายการความสามารถ
- ตัวจับเวลา นาฬิกาปลุก และการแจ้งเตือน พร้อม popup/เสียงเมื่อครบเวลา
- ดู CPU, RAM, ดิสก์, แบตเตอรี่ และเครือข่าย
- ค้นหา/เปิด/สร้าง/ย้าย/จัดหมวดไฟล์ โดยงานที่ย้ายหรือสร้างไฟล์ต้องยืนยันก่อน
- อัปโหลด PDF เพื่อสรุปและถามคำถามจากเอกสารด้วย Gemini 2.5
- เปิดกล้อง ถ่ายภาพ อ่านข้อความ และตรวจวัตถุด้วย Gemini Vision
- ควบคุม Music, อ่าน Calendar, สร้างรายการใน Reminders และเปิดอีเมลฉบับร่างบน macOS
- Thai male neural text-to-speech (`th-TH-NiwatNeural`) พร้อมปุ่มเล่นซ้ำเมื่อเบราว์เซอร์บล็อก autoplay
- Confirmation tokens (30 seconds) for actions marked as medium or high risk.

## Run locally

แนะนำ **Python 3.11+** บน macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn apps.backend.main:app --host 127.0.0.1 --port 8000
```

บน Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn apps.backend.main:app --host 127.0.0.1 --port 8000
```

เปิด `http://127.0.0.1:8000` และอนุญาต Microphone/Camera เมื่อใช้ฟังก์ชันนั้น Chromium รองรับคำสั่งเสียงได้สม่ำเสมอกว่า Safari เนื่องจากใช้ Web Speech API สร้าง Gemini API key ที่ [Google AI Studio](https://aistudio.google.com/app/apikey), ใส่เป็น `GEMINI_API_KEY` ใน `.env` แล้ว restart แอป ค่าเริ่มต้นคือ `gemini-2.5-flash`; คำสั่งในเครื่องที่ไม่ใช้ AI ยังทำงานได้เมื่อไม่มี key

> `pywebview` and PyInstaller are installed only on Windows because the native executable is built on its target OS.

JARVIS ใช้ Edge TTS จึงต้องเชื่อมต่ออินเทอร์เน็ตเพื่อสร้างเสียงผู้ชาย หาก browser ป้องกัน autoplay ให้กดปุ่ม `เล่นเสียงผู้ชาย` ใต้ข้อความตอบกลับ

## Windows desktop package (next step)

The project already includes `apps/desktop/main.py`, which opens the dashboard inside a native WebView window. Build it on Windows with:

```powershell
.\.venv\Scripts\Activate.ps1
.\scripts\build_windows.ps1
```

This produces `dist\\JARVIS\\JARVIS.exe`. Build on Windows so PyInstaller selects Windows binaries. The app stores its database and logs in `%LOCALAPPDATA%\\JARVIS`, never beside the installed executable.

## Try these commands

- `ตอนนี้กี่โมง`
- `เปิด YouTube`
- `ค้นหา Google เรื่อง Generative AI`
- `เปิด Notepad`
- `เปิด Visual Studio Code`
- `ตอนนี้ใช้ OS อะไร`
- `เปิดเพลง Golden Hour`
- `เปิดแอป Spotify`
- `เปิดเว็บไซต์ github.com`
- `ในเครื่องมีแอพอะไรบ้าง`
- `เปิดอะไรได้บ้าง`
- `ตั้งเวลา 10 นาที`
- `เตือนโทรหาลูกค้าตอนบ่ายสาม`
- `ดูสถานะเครื่อง`
- `ค้นหาไฟล์ invoice`
- `สร้างไฟล์ note.txt เนื้อหา นัดประชุม 10 โมง`
- `ย้ายไฟล์ invoice.pdf ไป Documents`
- `จัดหมวดไฟล์ใน Downloads`
- `สรุป PDF`
- `เปิดกล้อง`
- `หยุดเพลง` / `เพลงถัดไป` / `ปรับเสียง 40`
- `ปฏิทินวันนี้`
- `เพิ่มสิ่งที่ต้องทำ ซื้อของ`
- `ร่างอีเมลถึง name@example.com เรื่อง นัดประชุม`

## สิทธิ์บน macOS

ครั้งแรก macOS อาจถามสิทธิ์ Camera, Microphone, Notifications และ Automation สำหรับ Music, Calendar หรือ Reminders ให้กดยอมรับเฉพาะความสามารถที่ต้องการใช้ JARVIS ไม่ส่งอีเมลเอง แต่เปิดเป็นฉบับร่างให้ตรวจและกดส่งด้วยตัวเอง การแจ้งเตือนและตัวจับเวลาต้องเปิด JARVIS Core และหน้า dashboard ค้างไว้

## Platform-specific application mapping

JARVIS detects the OS at runtime. The same safe commands open these applications:

| Command | Windows | macOS |
| --- | --- | --- |
| `เปิด Notepad` | Notepad | TextEdit |
| `เปิด Calculator` | Calculator | Calculator |
| `เปิด Visual Studio Code` | Visual Studio Code | Visual Studio Code |
| `เปิดแอปรูปภาพ` | Microsoft Photos | Photos |

On macOS, JARVIS finds application bundles from `/Applications` and `~/Applications`. On Windows, it finds shortcuts from the current-user and all-user Start Menu folders, in addition to safe built-in aliases such as Notepad and Calculator. JARVIS opens only a matched path or known command and never passes a user or AI-generated string to a shell.
