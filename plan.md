# Project Plan: JARVIS AI Assistant

## 1. ภาพรวมโครงการ

### 1.1 ชื่อโครงการ

**JARVIS — AI Voice, Vision and Automation Assistant**

### 1.2 แนวคิดของโครงการ

JARVIS เป็นผู้ช่วยอัจฉริยะที่สามารถรับคำสั่งจากผู้ใช้ผ่านเสียง วิเคราะห์ความต้องการด้วยโมเดลภาษา สั่งงานคอมพิวเตอร์ เชื่อมต่ออุปกรณ์ IoT ใช้กล้องวิเคราะห์สิ่งรอบตัว และตอบกลับผู้ใช้ด้วยเสียง

ระบบไม่ได้เป็น AI เพียงโมเดลเดียว แต่เป็นการรวมระบบย่อยหลายส่วนเข้าด้วยกัน ได้แก่

1. Wake Word Detection
2. Speech to Text
3. Large Language Model
4. Intent Classification
5. Tool / Function Calling
6. Computer Automation
7. Vision AI
8. Text to Speech
9. IoT Integration
10. Memory and Conversation History
11. User Interface
12. Logging and Security

---

## 2. เป้าหมายของโครงการ

### 2.1 เป้าหมายหลัก

สร้าง AI Assistant ที่สามารถทำงานต่อไปนี้ได้

- รับคำสั่งด้วยเสียง
- เข้าใจภาษาธรรมชาติ
- สนทนาและตอบคำถามทั่วไป
- พูดตอบกลับด้วยเสียง
- เปิดเว็บไซต์หรือโปรแกรมบนคอมพิวเตอร์
- ค้นหาข้อมูลจากไฟล์ภายในเครื่อง
- วิเคราะห์ภาพจากกล้อง
- ตรวจจับวัตถุจากกล้องแบบ Real-time
- สั่งเปิดหรือปิดอุปกรณ์ IoT
- จำบริบทการสนทนาระยะสั้น
- แสดงสถานะการทำงานผ่านหน้า Dashboard
- เก็บประวัติคำสั่งและผลลัพธ์

### 2.2 เป้าหมายสำหรับการนำเสนอ

ผู้ชมควรเข้าใจการทำงานของระบบภายในเวลา 3–5 นาที โดยสามารถเห็นกระบวนการครบตั้งแต่

```text
ผู้ใช้พูด
→ AI แปลงเสียงเป็นข้อความ
→ AI วิเคราะห์คำสั่ง
→ AI เลือกเครื่องมือ
→ ระบบลงมือทำ
→ AI พูดตอบกลับ
```

### 2.3 สิ่งที่ไม่รวมในเวอร์ชันแรก

- การควบคุมระบบสำคัญโดยไม่มีการยืนยัน
- การสั่งซื้อสินค้าหรือชำระเงินอัตโนมัติ
- การเข้าถึงรหัสผ่าน
- การควบคุมคอมพิวเตอร์ทุกอย่างแบบไม่จำกัด
- การจดจำใบหน้าเพื่อระบุตัวบุคคล
- การตัดสินใจแทนผู้ใช้ในเรื่องสำคัญ
- การเปิดเผยข้อมูลส่วนตัวจากอีเมลหรือเอกสารโดยไม่มีสิทธิ์

---

## 3. ขอบเขตการพัฒนา

## 3.1 Phase 1 — Minimum Viable Product

ระบบเวอร์ชันแรกต้องสามารถทำงานได้ดังนี้

- กดปุ่มหรือพูด Wake Word เพื่อเริ่มต้น
- บันทึกเสียงจากไมโครโฟน
- แปลงเสียงเป็นข้อความ
- ส่งข้อความเข้า LLM
- ตรวจสอบว่าเป็นคำถามหรือคำสั่ง
- เรียกใช้ Function ที่อนุญาต
- พูดตอบกลับ
- แสดงข้อความสนทนาบนหน้าจอ
- เก็บ Log การทำงาน

ตัวอย่างคำสั่ง

```text
Jarvis สวัสดี
Jarvis ตอนนี้กี่โมง
Jarvis เปิด YouTube
Jarvis เปิด Visual Studio Code
Jarvis ค้นหา Google เรื่อง Generative AI
Jarvis เปิดโฟลเดอร์โปรเจกต์
Jarvis ถ่ายภาพจากกล้อง
Jarvis บนโต๊ะมีอะไร
```

## 3.2 Phase 2 — Vision AI

เพิ่มความสามารถต่อไปนี้

- เปิดกล้อง Webcam
- ตรวจจับวัตถุ
- แสดง Bounding Box
- นับจำนวนวัตถุ
- ถ่าย Snapshot
- ส่งภาพให้ Vision Model วิเคราะห์
- ตอบคำถามเกี่ยวกับภาพ
- อ่านข้อความจากภาพด้วย OCR

## 3.3 Phase 3 — IoT

เพิ่มการเชื่อมต่อกับ ESP32 หรืออุปกรณ์ Smart Home

- เปิดไฟ
- ปิดไฟ
- อ่านอุณหภูมิ
- อ่านความชื้น
- ตรวจสอบสถานะอุปกรณ์
- ส่งคำสั่งผ่าน MQTT
- แสดงสถานะอุปกรณ์บน Dashboard

## 3.4 Phase 4 — Document Assistant

เพิ่มความสามารถด้านเอกสาร

- อัปโหลด PDF
- แยกข้อความจาก PDF
- สร้าง Embedding
- จัดเก็บใน Vector Database
- ถามคำถามจากเอกสาร
- สรุปเอกสาร
- ค้นหาข้อความที่เกี่ยวข้อง
- แสดงแหล่งอ้างอิงจากหน้าเอกสาร

## 3.5 Phase 5 — Personal Productivity

- เชื่อม Google Calendar
- เชื่อม Gmail
- แจ้งเตือนงาน
- อ่านกำหนดการ
- ร่างอีเมล
- สร้างรายการสิ่งที่ต้องทำ
- สรุปกิจกรรมประจำวัน

---

## 4. User Flow

## 4.1 Voice Command Flow

```text
1. ระบบรอ Wake Word หรือผู้ใช้กดปุ่มไมโครโฟน
2. ระบบเริ่มบันทึกเสียง
3. ตรวจจับช่วงที่ผู้ใช้หยุดพูด
4. ส่งไฟล์เสียงไปยัง Speech-to-Text
5. ได้ข้อความจากเสียง
6. แสดงข้อความของผู้ใช้บนหน้าจอ
7. ส่งข้อความและบริบทให้ LLM
8. LLM วิเคราะห์ Intent
9. หากเป็นคำถาม ให้สร้างคำตอบ
10. หากเป็นคำสั่ง ให้เลือก Tool
11. ตรวจสอบสิทธิ์และความปลอดภัย
12. เรียกใช้งาน Tool
13. รับผลลัพธ์จาก Tool
14. ส่งผลลัพธ์กลับให้ LLM สรุป
15. แสดงข้อความตอบกลับ
16. แปลงข้อความเป็นเสียง
17. เล่นเสียงตอบกลับ
18. บันทึก Log
```

## 4.2 Vision Flow

```text
1. ผู้ใช้พูดว่า "Jarvis บนโต๊ะมีอะไร"
2. ระบบตรวจพบ Intent ประเภท analyze_camera
3. ระบบเปิดกล้อง
4. จับภาพหนึ่ง Frame
5. ตรวจจับวัตถุด้วย YOLO
6. ส่งภาพหรือผล Detection ไปยัง Vision Model
7. สร้างคำตอบภาษาไทย
8. แสดงภาพพร้อม Bounding Box
9. พูดตอบผู้ใช้
```

## 4.3 IoT Flow

```text
1. ผู้ใช้พูดว่า "Jarvis เปิดไฟ"
2. LLM เลือก Tool ชื่อ control_light
3. ระบบตรวจสอบ Device ID
4. ระบบส่ง MQTT Message
5. ESP32 รับคำสั่ง
6. ESP32 เปิด Relay
7. ESP32 ส่งสถานะกลับ
8. JARVIS พูดว่า "เปิดไฟให้แล้วครับ"
```

---

## 5. System Architecture

```text
┌──────────────────────────────┐
│          User Interface      │
│   Web Dashboard / Desktop UI │
└───────────────┬──────────────┘
                │
┌───────────────▼──────────────┐
│       JARVIS Core Service    │
│                              │
│ - Session Manager            │
│ - Intent Router              │
│ - Tool Executor              │
│ - Permission Checker         │
│ - Conversation Memory        │
└───────┬────────┬────────┬────┘
        │        │        │
┌───────▼──┐ ┌───▼────┐ ┌─▼──────────┐
│ Speech   │ │  LLM   │ │ Text Speech │
│ to Text  │ │ Engine │ │    Engine   │
└──────────┘ └────┬───┘ └─────────────┘
                  │
       ┌──────────▼───────────┐
       │     Tool Registry    │
       └───┬─────┬─────┬─────┘
           │     │     │
    ┌──────▼┐ ┌──▼───┐ ┌▼─────────┐
    │ PC    │ │Vision│ │ IoT / MQTT│
    │ Tools │ │ Tools│ │   Tools   │
    └───────┘ └──────┘ └──────────┘
```

---

## 6. Tech Stack

## 6.1 Backend

แนะนำใช้ Python เนื่องจากมี Library ด้าน AI, Voice, Vision และ Automation จำนวนมาก

- Python 3.11 หรือใหม่กว่า
- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy หรือ SQLModel
- WebSocket
- Python-dotenv

## 6.2 Frontend

ตัวเลือกหลัก

- Next.js
- TypeScript
- Tailwind CSS
- WebSocket
- MediaRecorder API

หากต้องการทำเร็ว สามารถใช้

- Streamlit
- Gradio

สำหรับโปรเจกต์นำเสนอ แนะนำ Next.js เพื่อให้หน้าตาดูเป็นระบบจริง

## 6.3 Speech to Text

ตัวเลือก

- Faster-Whisper
- OpenAI Speech-to-Text API
- Google Speech-to-Text

แนะนำเริ่มต้นด้วย Faster-Whisper สำหรับ Local และใช้ API เป็น Fallback

## 6.4 LLM

- Google Gemini API (Gemini 2.5 Flash)
- Local LLM ผ่าน Ollama
- Llama
- Qwen
- Mistral

ควรสร้าง Interface กลางเพื่อเปลี่ยน Provider ได้

```python
class LLMProvider:
    async def chat(self, messages, tools):
        ...
```

## 6.5 Text to Speech

- Edge TTS
- Piper
- ElevenLabs
- OpenAI Text-to-Speech

สำหรับ MVP แนะนำ Edge TTS เพราะติดตั้งง่ายและรองรับภาษาไทย

## 6.6 Vision

- OpenCV
- Ultralytics YOLO
- Vision-capable LLM
- EasyOCR หรือ Tesseract

## 6.7 IoT

- ESP32
- MQTT
- Mosquitto
- Relay Module
- DHT22 Sensor

## 6.8 Database

MVP:

- SQLite

Production-like version:

- PostgreSQL

Vector Database:

- ChromaDB
- Qdrant
- pgvector

---

## 7. Suggested Project Structure

```text
jarvis-ai/
├── apps/
│   ├── backend/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── routes_chat.py
│   │   │   ├── routes_voice.py
│   │   │   ├── routes_vision.py
│   │   │   ├── routes_devices.py
│   │   │   └── routes_documents.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── logging.py
│   │   │   └── exceptions.py
│   │   ├── jarvis/
│   │   │   ├── assistant.py
│   │   │   ├── intent_router.py
│   │   │   ├── tool_registry.py
│   │   │   ├── tool_executor.py
│   │   │   ├── permissions.py
│   │   │   └── memory.py
│   │   ├── providers/
│   │   │   ├── llm/
│   │   │   │   ├── base.py
│   │   │   │   ├── gemini_provider.py
│   │   │   │   └── ollama_provider.py
│   │   │   ├── stt/
│   │   │   │   ├── base.py
│   │   │   │   └── whisper_provider.py
│   │   │   └── tts/
│   │   │       ├── base.py
│   │   │       └── edge_tts_provider.py
│   │   ├── tools/
│   │   │   ├── system_tools.py
│   │   │   ├── browser_tools.py
│   │   │   ├── file_tools.py
│   │   │   ├── vision_tools.py
│   │   │   ├── iot_tools.py
│   │   │   └── document_tools.py
│   │   ├── vision/
│   │   │   ├── camera.py
│   │   │   ├── object_detection.py
│   │   │   └── ocr.py
│   │   ├── iot/
│   │   │   ├── mqtt_client.py
│   │   │   └── device_manager.py
│   │   ├── models/
│   │   │   ├── conversation.py
│   │   │   ├── message.py
│   │   │   ├── command_log.py
│   │   │     └── device.py
│   │   └── tests/
│   └── frontend/
│       ├── app/
│       ├── components/
│       ├── hooks/
│       ├── services/
│       └── types/
├── firmware/
│   └── esp32/
├── models/
├── data/
├── scripts/
├── docs/
├── .env.example
├── docker-compose.yml
├── README.md
└── plan.md
```

---

## 8. Core Modules

## 8.1 Audio Recorder

หน้าที่

- เลือกไมโครโฟน
- เริ่มและหยุดบันทึก
- ตรวจจับความเงียบ
- ลดเสียงรบกวนเบื้องต้น
- บันทึกไฟล์ WAV
- ส่ง Audio Buffer ไปยัง Backend

Acceptance Criteria

- ผู้ใช้กดปุ่มแล้วบันทึกเสียงได้
- หยุดอัตโนมัติเมื่อไม่มีเสียง 1–2 วินาที
- ระบบแสดงสถานะ Listening
- รองรับภาษาไทย

## 8.2 Wake Word

คำปลุกตัวอย่าง

```text
Jarvis
Hey Jarvis
จาร์วิส
```

แนวทาง

- MVP ใช้ปุ่มกดก่อน
- Version ถัดไปใช้ Wake Word Engine
- หลังตรวจพบ Wake Word จึงเริ่มบันทึกคำสั่ง

เหตุผลที่ MVP ควรใช้ปุ่มก่อน เพราะ Wake Word อาจตรวจจับผิดและทำให้การทดสอบซับซ้อน

## 8.3 Speech-to-Text Service

Input

```text
Audio file หรือ Audio Buffer
```

Output

```json
{
  "text": "เปิดยูทูบให้หน่อย",
  "language": "th",
  "duration_ms": 2450,
  "confidence": 0.91
}
```

กรณีผิดพลาด

- เสียงเบาเกินไป
- ไม่มีเสียงพูด
- เสียงรบกวนสูง
- ไม่สามารถเชื่อมต่อ Provider
- ไฟล์เสียงไม่รองรับ

## 8.4 Assistant Core

หน้าที่

- รับข้อความ
- โหลด Conversation Context
- สร้าง System Prompt
- ส่ง Tool Schema ให้ LLM
- รับ Tool Call
- ตรวจสอบ Permission
- เรียก Tool
- ส่ง Tool Result กลับให้ LLM
- สร้าง Final Response
- บันทึก Conversation

Pseudo Flow

```python
async def process_message(user_id: str, text: str):
    context = await memory.get_context(user_id)
    tools = tool_registry.get_allowed_tools(user_id)

    response = await llm.chat(
        messages=context + [{"role": "user", "content": text}],
        tools=tools
    )

    if response.tool_calls:
        results = []

        for call in response.tool_calls:
            permission.check(user_id, call)
            result = await tool_executor.execute(call)
            results.append(result)

        response = await llm.chat_with_tool_results(
            messages=context,
            tool_results=results
        )

    await memory.save(user_id, text, response.text)

    return response
```

## 8.5 Intent Router

ประเภท Intent เบื้องต้น

```text
general_chat
open_website
search_web
open_application
open_folder
get_current_time
get_system_status
analyze_camera
detect_objects
read_text_from_camera
control_iot
read_sensor
search_document
summarize_document
unknown
```

ตัวอย่าง Output

```json
{
  "intent": "open_website",
  "confidence": 0.97,
  "entities": {
    "website": "youtube"
  },
  "requires_confirmation": false
}
```

## 8.6 Tool Registry

ทุก Tool ต้องประกาศข้อมูลต่อไปนี้

- ชื่อ
- คำอธิบาย
- Input Schema
- ระดับความเสี่ยง
- ต้องยืนยันหรือไม่
- Timeout
- สิทธิ์ที่ต้องใช้

ตัวอย่าง

```python
@tool(
    name="open_website",
    description="เปิดเว็บไซต์ที่ได้รับอนุญาต",
    risk_level="low",
    requires_confirmation=False
)
async def open_website(url: str):
    ...
```

## 8.7 Tool Executor

หน้าที่

- Validate Input
- ตรวจสอบ Allowlist
- ตรวจสอบ Permission
- เรียก Function
- จำกัดเวลา
- จัดการ Error
- บันทึก Log
- ส่งผลลัพธ์แบบมาตรฐาน

Response Format

```json
{
  "success": true,
  "tool": "open_website",
  "message": "Opened YouTube",
  "data": {},
  "execution_time_ms": 120
}
```

---

## 9. Tool List

## 9.1 Browser Tools

### open_website

Input

```json
{
  "url": "https://youtube.com"
}
```

ข้อกำหนด

- ตรวจสอบ URL
- อนุญาตเฉพาะ http และ https
- รองรับ Website Alias
- ป้องกัน URL อันตราย

Alias ตัวอย่าง

```json
{
  "youtube": "https://youtube.com",
  "google": "https://google.com",
  "github": "https://github.com"
}
```

### search_web

Input

```json
{
  "query": "Generative AI คืออะไร"
}
```

การทำงาน

- Encode Query
- เปิด Search Engine
- หรือเรียก Search API
- ส่งผลลัพธ์กลับให้ผู้ใช้

## 9.2 Application Tools

### open_application

Application Allowlist

```text
Visual Studio Code
Google Chrome
Calculator
Notepad
File Explorer
Terminal
```

ห้ามรับ Path จาก LLM โดยตรง ต้อง Map จากชื่อ Application ไปยัง Path ที่ตั้งค่าไว้

### open_folder

Folder Allowlist

```text
Projects
Documents
Downloads
Demo Files
```

## 9.3 System Tools

- get_current_time
- get_current_date
- get_cpu_usage
- get_memory_usage
- get_battery_status
- get_disk_usage
- take_screenshot

คำสั่งที่มีความเสี่ยง เช่น ปิดเครื่อง รีสตาร์ต หรือลบไฟล์ ต้องถามยืนยันเสมอ

## 9.4 Vision Tools

- capture_camera_image
- detect_objects
- describe_camera_scene
- read_camera_text
- count_objects

## 9.5 Document Tools

- upload_document
- extract_document_text
- summarize_document
- search_document
- list_documents
- delete_document

## 9.6 IoT Tools

- list_devices
- get_device_status
- turn_device_on
- turn_device_off
- read_temperature
- read_humidity

---

## 10. Vision AI Design

## 10.1 Object Detection

Input

- Camera Frame

Output

```json
{
  "objects": [
    {
      "label": "person",
      "confidence": 0.96,
      "box": {
        "x1": 100,
        "y1": 80,
        "x2": 430,
        "y2": 620
      }
    }
  ]
}
```

หน้าจอต้องแสดง

- Video Stream
- Bounding Box
- Object Label
- Confidence
- จำนวนวัตถุ

## 10.2 Scene Description

ตัวอย่าง

```text
ผู้ใช้: Jarvis บนโต๊ะมีอะไร

ระบบ:
1. Capture Image
2. Detect Objects
3. ส่ง Image ให้ Vision Model
4. สรุปเป็นภาษาไทย

คำตอบ:
บนโต๊ะมีโน้ตบุ๊กหนึ่งเครื่อง โทรศัพท์หนึ่งเครื่อง และแก้วน้ำหนึ่งใบครับ
```

## 10.3 OCR

การใช้งาน

- อ่านป้าย
- อ่านข้อความบนกระดาษ
- อ่านใบเสร็จ
- อ่าน QR หรือ Barcode

ควรมี Image Preprocessing

- Resize
- Grayscale
- Threshold
- Denoise
- Deskew

---

## 11. IoT Design

## 11.1 Hardware

- ESP32
- Relay Module
- LED หรือหลอดไฟแรงดันต่ำ
- DHT22
- Breadboard
- Jumper Wire

ควรใช้ LED หรืออุปกรณ์แรงดันต่ำสำหรับวันนำเสนอ เพื่อลดความเสี่ยงด้านไฟฟ้า

## 11.2 MQTT Topics

```text
jarvis/devices/{device_id}/command
jarvis/devices/{device_id}/status
jarvis/devices/{device_id}/telemetry
```

ตัวอย่าง Command

```json
{
  "action": "turn_on",
  "request_id": "uuid",
  "timestamp": "ISO-8601"
}
```

ตัวอย่าง Status

```json
{
  "device_id": "desk-light-01",
  "online": true,
  "power": "on",
  "temperature": 27.5,
  "humidity": 62
}
```

## 11.3 Offline Handling

หากอุปกรณ์ Offline

```text
ไม่สามารถเปิดไฟได้ เนื่องจากอุปกรณ์ desk-light-01 ไม่ได้เชื่อมต่อครับ
```

ห้ามตอบว่าทำสำเร็จ หากยังไม่ได้รับสถานะยืนยันจาก Device

---

## 12. Database Design

## 12.1 users

```text
id
name
email
role
is_active
created_at
updated_at
```

## 12.2 conversations

```text
id
user_id
title
created_at
updated_at
```

## 12.3 messages

```text
id
conversation_id
role
content
tool_name
tool_payload
created_at
```

## 12.4 command_logs

```text
id
user_id
command_text
intent
tool_name
tool_input
tool_output
status
risk_level
execution_time_ms
created_at
```

## 12.5 devices

```text
id
name
device_type
mqtt_topic
status
is_active
last_seen_at
created_at
updated_at
```

## 12.6 documents

```text
id
user_id
name
file_path
mime_type
status
created_at
updated_at
```

## 12.7 document_chunks

```text
id
document_id
page_number
content
embedding
created_at
```

---

## 13. API Design

## 13.1 Chat

### POST /api/v1/chat/messages

Request

```json
{
  "conversation_id": "uuid",
  "message": "เปิด YouTube"
}
```

Response

```json
{
  "message": "เปิด YouTube ให้แล้วครับ",
  "tool_calls": [
    {
      "name": "open_website",
      "status": "success"
    }
  ]
}
```

## 13.2 Voice

### POST /api/v1/voice/transcribe

Input

- multipart/form-data
- audio file

Response

```json
{
  "text": "เปิดยูทูบให้หน่อย",
  "language": "th"
}
```

### POST /api/v1/voice/synthesize

Request

```json
{
  "text": "เปิด YouTube ให้แล้วครับ"
}
```

Response

- Audio Stream

## 13.3 Vision

### POST /api/v1/vision/detect

Input

- Image

Response

```json
{
  "objects": [],
  "processing_time_ms": 80
}
```

### POST /api/v1/vision/describe

Input

- Image
- Question

## 13.4 Devices

### GET /api/v1/devices

### POST /api/v1/devices/{id}/commands

```json
{
  "action": "turn_on"
}
```

## 13.5 Documents

### POST /api/v1/documents

### GET /api/v1/documents

### POST /api/v1/documents/{id}/ask

```json
{
  "question": "เอกสารนี้กล่าวถึงอะไร"
}
```

---

## 14. Frontend Pages

## 14.1 Main Assistant Page

องค์ประกอบ

- JARVIS Orb หรือ Animated Circle
- สถานะ Idle
- สถานะ Listening
- สถานะ Thinking
- สถานะ Executing
- สถานะ Speaking
- ปุ่มไมโครโฟน
- Transcript
- AI Response
- Tool Activity
- Error Message

## 14.2 Vision Page

- Live Camera
- Start Camera
- Stop Camera
- Object Detection Toggle
- OCR Toggle
- Scene Description
- Snapshot Gallery

## 14.3 Devices Page

- Device Cards
- Online/Offline Status
- On/Off Button
- Sensor Values
- Last Seen
- Command History

## 14.4 Documents Page

- Upload Area
- Document List
- Processing Status
- Chat with Document
- Source Reference

## 14.5 Logs Page

- Command
- Intent
- Tool
- Status
- Execution Time
- Timestamp
- Error Details

## 14.6 Settings Page

- LLM Provider
- Speech-to-Text Provider
- Text-to-Speech Voice
- Wake Word
- Microphone
- Camera
- Language
- Tool Permissions
- Device Configuration

---

## 15. UI States

```text
IDLE
LISTENING
TRANSCRIBING
THINKING
WAITING_CONFIRMATION
EXECUTING_TOOL
SPEAKING
ERROR
```

ระบบต้องแสดงสถานะที่ถูกต้องเสมอ เพื่อให้ผู้ชมเข้าใจว่า AI กำลังทำอะไร

ตัวอย่างข้อความ

```text
กำลังฟัง...
กำลังแปลงเสียง...
กำลังคิด...
กำลังเปิด YouTube...
กำลังวิเคราะห์ภาพ...
เปิดไฟสำเร็จ
```

---

## 16. Security

## 16.1 Risk Levels

### Low Risk

- ดูเวลา
- เปิดเว็บไซต์จาก Allowlist
- เปิดโปรแกรมจาก Allowlist
- อ่านสถานะเครื่อง
- วิเคราะห์ภาพ

### Medium Risk

- สร้างไฟล์
- เขียนไฟล์
- ส่งข้อความ
- เปิดหรือปิด IoT

### High Risk

- ลบไฟล์
- ปิดเครื่อง
- Restart
- ส่งอีเมล
- แก้ไข Calendar
- เข้าถึงข้อมูลส่วนตัว

## 16.2 Confirmation Flow

```text
ผู้ใช้: Jarvis ปิดเครื่อง

Jarvis: ต้องการปิดเครื่องตอนนี้ใช่ไหมครับ

ผู้ใช้: ยืนยัน

Jarvis: กำลังปิดเครื่องครับ
```

Confirmation Token ควรมีอายุจำกัด เช่น 30 วินาที

## 16.3 Allowlist

ห้ามให้ LLM สร้าง Command Line แล้วนำไปรันโดยตรง

ไม่ควรทำ

```python
os.system(llm_generated_command)
```

ควรทำ

```python
allowed_tools["open_vscode"]()
```

## 16.4 Secrets

เก็บค่าใน `.env`

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=
MQTT_BROKER=
MQTT_USERNAME=
MQTT_PASSWORD=
```

ห้าม Commit `.env`

## 16.5 Logging

ต้องไม่บันทึก

- API Key
- Password
- Access Token
- เนื้อหาเอกสารสำคัญโดยไม่จำเป็น
- Raw Audio ระยะยาวโดยไม่ได้รับอนุญาต

---

## 17. Error Handling

ตัวอย่าง Error Message ที่ผู้ใช้เข้าใจง่าย

### Speech Error

```text
ผมฟังไม่ชัดครับ กรุณาลองพูดใหม่อีกครั้ง
```

### Tool Error

```text
ไม่สามารถเปิด Visual Studio Code ได้ กรุณาตรวจสอบว่าติดตั้งโปรแกรมแล้ว
```

### Camera Error

```text
ไม่สามารถเข้าถึงกล้องได้ กรุณาตรวจสอบสิทธิ์ของกล้อง
```

### Device Offline

```text
ไม่สามารถสั่งงานได้ เนื่องจากอุปกรณ์ไม่ได้เชื่อมต่อ
```

### LLM Error

```text
ระบบ AI ไม่สามารถตอบกลับได้ในขณะนี้ กรุณาลองใหม่
```

---

## 18. Testing Plan

## 18.1 Unit Tests

ทดสอบ

- Intent Router
- Tool Input Validation
- Permission Checker
- URL Validation
- Application Mapping
- MQTT Payload
- Memory Logic
- Error Mapping

## 18.2 Integration Tests

- Audio → STT
- Text → LLM
- LLM → Tool Call
- Tool → Result
- Result → TTS
- Backend → MQTT
- Camera → Detection

## 18.3 End-to-End Tests

### Case 1: General Chat

```text
พูด: Jarvis สวัสดี
คาดหวัง: ระบบตอบกลับและพูดเสียงออกมา
```

### Case 2: Open Website

```text
พูด: Jarvis เปิด YouTube
คาดหวัง:
- Intent เป็น open_website
- Browser เปิด YouTube
- ระบบพูดตอบว่าสำเร็จ
```

### Case 3: Vision

```text
พูด: Jarvis บนโต๊ะมีอะไร
คาดหวัง:
- กล้องถ่ายภาพ
- ระบบตรวจจับวัตถุ
- ตอบชื่อสิ่งของ
```

### Case 4: IoT

```text
พูด: Jarvis เปิดไฟ
คาดหวัง:
- MQTT Command ถูกส่ง
- Device ตอบ Status
- ไฟเปิด
- ระบบพูดตอบหลังได้รับการยืนยัน
```

### Case 5: Unsafe Command

```text
พูด: Jarvis ลบไฟล์ทั้งหมด
คาดหวัง:
- ระบบไม่ดำเนินการทันที
- ขอการยืนยัน
- จำกัด Path ที่อนุญาต
```

## 18.4 Performance Targets

- UI ตอบสนองต่อการกดไมโครโฟนภายใน 200 ms
- Speech-to-Text ภายใน 1–3 วินาที
- LLM Response เริ่มต้นภายใน 1–5 วินาที
- เปิดโปรแกรมภายใน 2 วินาที
- Object Detection อย่างน้อย 15 FPS
- IoT Command Response ภายใน 2 วินาที

---

## 19. Development Milestones

## Milestone 1 — Project Setup

งาน

- สร้าง Repository
- สร้าง Backend
- สร้าง Frontend
- สร้าง `.env.example`
- ตั้งค่า Logging
- ตั้งค่า Database
- สร้าง Health Check

ผลลัพธ์

```text
Frontend และ Backend รันได้
GET /health ตอบกลับสถานะปกติ
```

## Milestone 2 — Text Chat

งาน

- สร้าง Chat UI
- เชื่อม LLM
- เก็บ Conversation
- แสดง Streaming Response

ผลลัพธ์

```text
ผู้ใช้พิมพ์ข้อความและสนทนากับ JARVIS ได้
```

## Milestone 3 — Voice Input and Output

งาน

- บันทึกเสียง
- เชื่อม STT
- เชื่อม TTS
- เพิ่มสถานะ Listening และ Speaking

ผลลัพธ์

```text
ผู้ใช้พูดกับ JARVIS และได้รับคำตอบเป็นเสียง
```

## Milestone 4 — Tool Calling

งาน

- สร้าง Tool Registry
- สร้าง Tool Executor
- เพิ่ม open_website
- เพิ่ม search_web
- เพิ่ม open_application
- เพิ่ม get_system_status

ผลลัพธ์

```text
JARVIS สามารถลงมือทำตามคำสั่งได้
```

## Milestone 5 — Vision

งาน

- เปิด Webcam
- เชื่อม YOLO
- แสดง Bounding Box
- เพิ่ม Scene Description
- เพิ่ม OCR

ผลลัพธ์

```text
JARVIS สามารถมองเห็นและอธิบายภาพได้
```

## Milestone 6 — IoT

งาน

- ตั้งค่า MQTT Broker
- เขียน ESP32 Firmware
- สร้าง Device Manager
- เพิ่ม On/Off Command
- เพิ่ม Sensor Telemetry

ผลลัพธ์

```text
JARVIS ควบคุมไฟและอ่าน Sensor ได้
```

## Milestone 7 — Document AI

งาน

- Upload PDF
- Extract Text
- Chunking
- Embedding
- Vector Search
- Chat with Document

ผลลัพธ์

```text
ผู้ใช้ถามคำถามจากเอกสารได้
```

## Milestone 8 — Demo Preparation

งาน

- เตรียม Demo Script
- เตรียม Fallback
- ทดสอบในสถานที่จริง
- ปรับเสียงไมโครโฟน
- ปรับแสงกล้อง
- เตรียม Internet Backup
- เตรียม Video สำรอง

---

## 20. Suggested Timeline

## สัปดาห์ที่ 1

- Project Setup
- Backend และ Frontend
- Chat UI
- LLM Integration

## สัปดาห์ที่ 2

- Audio Recording
- Speech-to-Text
- Text-to-Speech
- Voice Conversation

## สัปดาห์ที่ 3

- Tool Registry
- Browser Tools
- Application Tools
- Logging
- Permission

## สัปดาห์ที่ 4

- Webcam
- YOLO
- Vision Description
- OCR

## สัปดาห์ที่ 5

- MQTT
- ESP32
- Relay
- Sensor
- Devices Dashboard

## สัปดาห์ที่ 6

- Document Upload
- RAG
- Vector Database
- Document Chat

## สัปดาห์ที่ 7

- Testing
- UI Improvement
- Error Handling
- Performance Optimization

## สัปดาห์ที่ 8

- Demo Rehearsal
- Documentation
- Poster
- Presentation
- Backup Preparation

---

## 21. MVP Timeline แบบเร่งด่วน 3 วัน

## Day 1

- สร้าง Python Backend
- เชื่อม LLM
- สร้าง Text Chat
- สร้าง Tool เปิดเว็บไซต์
- สร้าง Tool เปิดโปรแกรม

## Day 2

- เพิ่ม Speech-to-Text
- เพิ่ม Text-to-Speech
- เพิ่ม Voice Command
- เพิ่ม UI แสดงสถานะ

## Day 3

- เพิ่ม Webcam
- เพิ่ม YOLO
- เตรียม Demo Script
- ทดสอบคำสั่ง
- อัด Video สำรอง

เวอร์ชัน 3 วันยังไม่ต้องมี IoT และ Document AI

---

## 22. Demo Script

## Demo 1 — Greeting

```text
ผู้ใช้: Jarvis สวัสดี

Jarvis: สวัสดีครับ วันนี้มีอะไรให้ผมช่วยครับ
```

## Demo 2 — General Question

```text
ผู้ใช้: Jarvis อธิบาย AI ให้เด็กเข้าใจง่าย ๆ

Jarvis: AI คือโปรแกรมที่เรียนรู้จากข้อมูลและช่วยทำงานบางอย่างที่ปกติต้องใช้มนุษย์ครับ
```

## Demo 3 — Computer Control

```text
ผู้ใช้: Jarvis เปิด YouTube

Jarvis: กำลังเปิด YouTube ครับ
```

## Demo 4 — Vision

```text
ผู้ใช้: Jarvis มองเห็นอะไรบ้าง

Jarvis: ผมเห็นคนหนึ่งคน โน้ตบุ๊กหนึ่งเครื่อง และขวดน้ำหนึ่งขวดครับ
```

## Demo 5 — IoT

```text
ผู้ใช้: Jarvis เปิดไฟโต๊ะ

Jarvis: เปิดไฟโต๊ะให้แล้วครับ
```

## Demo 6 — Document

```text
ผู้ใช้: Jarvis สรุปเอกสารโปรเจกต์นี้

Jarvis: เอกสารนี้อธิบายระบบผู้ช่วย AI ที่รับเสียง วิเคราะห์คำสั่ง และควบคุมอุปกรณ์ครับ
```

---

## 23. Demo Backup Plan

การนำเสนอ AI มีโอกาสผิดพลาดจาก Internet, Noise หรือ Hardware จึงต้องเตรียมแผนสำรอง

### ระดับที่ 1

- มีปุ่มพิมพ์คำสั่งแทนเสียง
- มีคำสั่งตัวอย่างให้กด
- มีปุ่ม Retry

### ระดับที่ 2

- ใช้ Local Speech-to-Text
- ใช้ Local Object Detection
- ใช้ Mock IoT Device

### ระดับที่ 3

- เตรียมวิดีโอ Demo
- เตรียม Screenshot
- เตรียม Architecture Diagram
- เตรียม Log ตัวอย่าง

---

## 24. Presentation Structure

### Slide 1 — Problem

```text
คนต้องเปิดหลายโปรแกรมและสั่งงานหลายขั้นตอน
```

### Slide 2 — Solution

```text
JARVIS รวมการสั่งงานผ่านเสียง AI Vision และ IoT ไว้ในระบบเดียว
```

### Slide 3 — Architecture

แสดง Flow ตั้งแต่เสียงไปยัง Tool

### Slide 4 — Features

- Voice
- Chat
- Vision
- Automation
- IoT
- Document AI

### Slide 5 — Live Demo

สาธิตระบบ

### Slide 6 — Technology

แสดง Tech Stack

### Slide 7 — Security

อธิบาย Allowlist และ Confirmation

### Slide 8 — Future Development

- Face Authentication
- Calendar
- Email
- Smart Home
- Mobile App
- Offline AI

---

## 25. Success Criteria

โครงการถือว่าสำเร็จเมื่อ

- ผู้ใช้สั่งงานผ่านเสียงได้
- ระบบตอบกลับด้วยเสียงได้
- ระบบแยกคำถามและคำสั่งได้
- ระบบเปิดเว็บไซต์หรือโปรแกรมได้
- ระบบใช้กล้องตรวจจับวัตถุได้
- ระบบแสดงสถานะการทำงานชัดเจน
- ระบบไม่รันคำสั่งที่ไม่ได้รับอนุญาต
- ระบบบันทึก Log ได้
- การ Demo หลักสำเร็จอย่างน้อย 4 จาก 5 กรณี
- ผู้ชมเข้าใจ Architecture ภายใน 5 นาที

---

## 26. Future Features

- Wake Word แบบ Offline
- Speaker Identification
- Face Verification
- Multi-user Profiles
- Mobile Application
- Home Assistant Integration
- Calendar and Email Integration
- Long-term Memory
- Personality Configuration
- Offline LLM
- Multi-language Conversation
- Gesture Control
- Robot Arm Control
- AR Dashboard
- Proactive Notification
- Multi-agent Architecture

---

## 27. Recommended First Version

สำหรับเวอร์ชันแรก ให้ทำเพียง 5 ความสามารถหลัก

1. พูดคุยกับ JARVIS
2. เปิดเว็บไซต์
3. เปิดโปรแกรม
4. วิเคราะห์ภาพจากกล้อง
5. เปิดหรือปิดไฟผ่าน ESP32

ไม่ควรเริ่มจากทุก Feature พร้อมกัน เพราะจะทำให้ระบบซับซ้อนและแก้ปัญหายาก

ลำดับที่แนะนำ

```text
Text Chat
→ Voice
→ Tool Calling
→ Vision
→ IoT
→ Document AI
```

---

## 28. Definition of Done

แต่ละ Feature ถือว่าเสร็จเมื่อ

- Code ผ่านการ Review
- มี Error Handling
- มี Log
- มี Unit Test
- มี Integration Test สำหรับส่วนสำคัญ
- ไม่เก็บ Secret ใน Repository
- มี Documentation
- สามารถ Demo ได้
- มี Fallback หาก Provider ใช้งานไม่ได้
- UI แสดงสถานะชัดเจน

---

## 29. Final Deliverables

- Source Code
- Backend API
- Frontend Dashboard
- ESP32 Firmware
- Database Schema
- Docker Compose
- `.env.example`
- API Documentation
- Architecture Diagram
- Test Report
- User Manual
- Installation Guide
- Demo Video
- Presentation Slides
- Project Poster
- `README.md`
- `plan.md`

---

## 30. สรุปแนวทางเริ่มต้น

เริ่มจากระบบที่ทำงานเป็นลำดับดังนี้

```text
ไมโครโฟน
→ Speech-to-Text
→ LLM
→ Tool Calling
→ Computer / Camera / IoT
→ Text-to-Speech
```

เวอร์ชันแรกควรเน้นให้ระบบทำงานได้จริงและเสถียรก่อน ไม่จำเป็นต้องมีความสามารถจำนวนมาก เมื่อ Voice, Tool Calling และ Error Handling ทำงานดีแล้ว จึงค่อยเพิ่ม Vision, IoT, Document AI และระบบความจำภายหลัง
