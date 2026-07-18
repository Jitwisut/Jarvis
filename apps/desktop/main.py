"""Launch the JARVIS web dashboard inside a native desktop window."""
from __future__ import annotations

import socket
import threading
import time

import uvicorn
import webview


HOST = "127.0.0.1"
PORT = 8765


def _run_core() -> None:
    uvicorn.run("apps.backend.main:app", host=HOST, port=PORT, log_level="warning")


def _wait_until_ready(timeout_seconds: float = 10) -> None:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(0.2)
            if client.connect_ex((HOST, PORT)) == 0:
                return
        time.sleep(0.1)
    raise RuntimeError("JARVIS Core could not start")


def main() -> None:
    threading.Thread(target=_run_core, name="jarvis-core", daemon=True).start()
    _wait_until_ready()
    webview.create_window(
        "JARVIS",
        f"http://{HOST}:{PORT}",
        width=1280,
        height=820,
        min_size=(900, 640),
        background_color="#090c17",
    )
    webview.start()


if __name__ == "__main__":
    main()

