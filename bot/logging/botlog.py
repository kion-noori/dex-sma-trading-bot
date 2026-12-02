"""Rotating append-only bot log."""
from __future__ import annotations

import time
from pathlib import Path

MAX_BYTES = 20_000_000


def _ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S %Z")


class BotLog:
    def __init__(self, path: Path, max_bytes: int = MAX_BYTES):
        self.path = path
        self.max_bytes = max_bytes

    def write(self, message: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists() and self.path.stat().st_size > self.max_bytes:
            self.path.replace(Path(str(self.path) + ".1"))
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(f"{_ts()} | {message}\n")
