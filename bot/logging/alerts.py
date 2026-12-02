"""Alerts go to a log file. Telegram is optional and used only when a token
is present in the environment. The token itself is never logged or written
to the config sheet.
"""
from __future__ import annotations

import os
import time
import urllib.parse
import urllib.request
from pathlib import Path


def _ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S %Z")


class AlertSink:
    def __init__(self, path: Path, token: str | None = None):
        self.path = path
        self.token = token if token is not None else os.environ.get("TELEGRAM_BOT_TOKEN")

    def emit(self, text: str, chat_id: str | None = None, enabled: bool = True) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(f"{_ts()} | {text}\n")
        if not (self.token and chat_id and enabled):
            return
        try:
            data = urllib.parse.urlencode({"chat_id": chat_id, "text": "[PAPER] " + text}).encode()
            urllib.request.urlopen(
                f"https://api.telegram.org/bot{self.token}/sendMessage",
                data=data,
                timeout=15,
            ).read()
        except Exception as exc:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(f"{_ts()} | telegram send failed: {type(exc).__name__}\n")
