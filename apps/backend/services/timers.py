from __future__ import annotations

import threading
import time
from dataclasses import asdict, dataclass
from uuid import uuid4


@dataclass
class TimerEntry:
    id: str
    label: str
    kind: str
    created_at: float
    deadline: float
    cancelled: bool = False
    acknowledged: bool = False

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["remaining_seconds"] = max(0, round(self.deadline - time.time()))
        payload["completed"] = not self.cancelled and self.deadline <= time.time()
        return payload


class TimerStore:
    def __init__(self) -> None:
        self._entries: dict[str, TimerEntry] = {}
        self._lock = threading.Lock()

    def create(self, seconds: int, label: str, kind: str = "timer") -> TimerEntry:
        if seconds <= 0 or seconds > 365 * 24 * 60 * 60:
            raise ValueError("ระยะเวลาต้องมากกว่า 0 และไม่เกิน 1 ปี")
        now = time.time()
        entry = TimerEntry(uuid4().hex, label or "ตัวจับเวลา", kind, now, now + seconds)
        with self._lock:
            self._entries[entry.id] = entry
        return entry

    def list(self) -> list[dict]:
        with self._lock:
            entries = list(self._entries.values())
        return [entry.to_dict() for entry in sorted(entries, key=lambda item: item.deadline)]

    def cancel_latest(self) -> TimerEntry:
        with self._lock:
            active = [entry for entry in self._entries.values() if not entry.cancelled and entry.deadline > time.time()]
            if not active:
                raise ValueError("ไม่มีตัวจับเวลาที่กำลังทำงานอยู่")
            latest = max(active, key=lambda item: item.created_at)
            latest.cancelled = True
            return latest

    def acknowledge(self, timer_id: str) -> None:
        with self._lock:
            entry = self._entries.get(timer_id)
            if entry:
                entry.acknowledged = True


timer_store = TimerStore()

