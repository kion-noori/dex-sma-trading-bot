"""Filesystem layout for runtime files (state, logs). Created on demand."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def _env_path(name: str, default: Path) -> Path:
    raw = os.environ.get(name)
    return Path(raw) if raw else default

STATE_DIR = _env_path("BOT_STATE_DIR", ROOT / "state")
LOG_DIR = _env_path("BOT_LOG_DIR", ROOT / "logs")
EXAMPLES_DIR = ROOT / "examples"

STATE_FILE = STATE_DIR / "state.json"
STATUS_JSON = STATE_DIR / "status.json"
STATUS_TXT = STATE_DIR / "status.txt"
TRADES_CSV = LOG_DIR / "trades.csv"
ALERTS_LOG = LOG_DIR / "alerts.log"
BOT_LOG = LOG_DIR / "bot.log"

def ensure_runtime_dirs() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
