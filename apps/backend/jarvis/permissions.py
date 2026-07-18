from __future__ import annotations

import secrets
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class PendingConfirmation:
    token: str
    tool_name: str
    arguments: dict[str, str]
    expires_at: float


class PermissionChecker:
    def __init__(self, ttl_seconds: int = 30) -> None:
        self.ttl_seconds = ttl_seconds
        self._pending: dict[str, PendingConfirmation] = {}

    def request(self, tool_name: str, arguments: dict[str, str]) -> PendingConfirmation:
        pending = PendingConfirmation(
            token=secrets.token_urlsafe(24),
            tool_name=tool_name,
            arguments=arguments,
            expires_at=time.time() + self.ttl_seconds,
        )
        self._pending[pending.token] = pending
        return pending

    def consume(self, token: str) -> PendingConfirmation | None:
        pending = self._pending.pop(token, None)
        if not pending or pending.expires_at < time.time():
            return None
        return pending

