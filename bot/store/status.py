"""Human-readable and JSON status snapshots the supervisor uses as a heartbeat."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def write_status(json_path: Path, text_path: Path, payload: dict[str, Any]) -> None:
    _atomic_write(json_path, json.dumps(payload, indent=1, default=str) + "\n")
    lines = [
        f"Paper bot status — {payload.get('updated')} | mode {payload.get('mode')} | "
        f"kill switch {payload.get('kill_switch')}",
        f"strategy: {payload.get('strategy_name', 'n/a')}",
    ]
    if payload.get("sheet_error"):
        lines.append(f"config error: {payload['sheet_error']}")
    for row in payload.get("rows") or []:
        lines.append("")
        lines.append(f"Row {row.get('row')} {row.get('name')}: {row.get('run')}")
        lines.append(
            f"  price {row.get('price')} | indicator {row.get('indicator')} | {row.get('data', '')}"
        )
        if row.get("problems"):
            lines.append("  problems: " + "; ".join(row["problems"]))
        if row.get("position"):
            lines.append(f"  position: {row['position']}")
    _atomic_write(text_path, "\n".join(lines) + "\n")
