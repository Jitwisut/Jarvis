from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from apps.backend.tools import system_tools
from apps.backend.tools import assistant_tools


@dataclass(frozen=True)
class Tool:
    name: str
    risk_level: str
    handler: Callable[..., str]


class ToolRegistry:
    def __init__(self) -> None:
        self.tools = {
            "get_current_time": Tool("get_current_time", "low", system_tools.get_current_time),
            "get_system_status": Tool("get_system_status", "low", system_tools.get_system_status),
            "list_applications": Tool("list_applications", "low", system_tools.list_applications),
            "system_details": Tool("system_details", "low", assistant_tools.system_details),
            "set_timer": Tool("set_timer", "low", assistant_tools.set_timer),
            "set_reminder": Tool("set_reminder", "low", assistant_tools.set_reminder),
            "list_timers": Tool("list_timers", "low", assistant_tools.list_timers),
            "cancel_timer": Tool("cancel_timer", "low", assistant_tools.cancel_timer),
            "open_website": Tool("open_website", "low", system_tools.open_website),
            "search_web": Tool("search_web", "low", system_tools.search_web),
            "play_music": Tool("play_music", "low", system_tools.play_music),
            "open_application": Tool("open_application", "low", system_tools.open_application),
            "search_files": Tool("search_files", "low", assistant_tools.search_files),
            "open_file": Tool("open_file", "low", assistant_tools.open_file),
            "create_file": Tool("create_file", "medium", assistant_tools.create_file),
            "move_file": Tool("move_file", "medium", assistant_tools.move_file),
            "organize_files": Tool("organize_files", "medium", assistant_tools.organize_files),
            "music_control": Tool("music_control", "low", assistant_tools.music_control),
            "calendar_today": Tool("calendar_today", "low", assistant_tools.calendar_today),
            "create_todo": Tool("create_todo", "medium", assistant_tools.create_todo),
            "draft_email": Tool("draft_email", "medium", assistant_tools.draft_email),
            "document_assistant": Tool("document_assistant", "low", assistant_tools.document_assistant),
            "camera_assistant": Tool("camera_assistant", "low", assistant_tools.camera_assistant),
        }

    def get(self, name: str) -> Tool:
        return self.tools[name]
