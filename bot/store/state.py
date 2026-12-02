"""Durable JSON state, rewritten atomically so a crash cannot leave a half file."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


class StateStore:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict[str, Any] = {"rows": {}}

    def load(self) -> dict[str, Any]:
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
            self.data.setdefault("rows", {})
        else:
            self.data = {"rows": {}}
        return self.data

    def save(self) -> None:
        _atomic_write(self.path, json.dumps(self.data, indent=1, default=str) + "\n")

    def row(self, row_id: str | int) -> dict[str, Any]:
        key = str(row_id)
        if key not in self.data["rows"]:
            self.data["rows"][key] = {"phase": "watching", "attempts": 0, "position": None}
        return self.data["rows"][key]

    def set_row(self, row_id: str | int, record: dict[str, Any]) -> None:
        self.data["rows"][str(row_id)] = record
