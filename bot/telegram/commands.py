"""Parse operator commands and expose the public help text.

Execution of take-profit, pause, and kill against the private strategy is
not implemented in this public snapshot. This module only parses input and
documents the command surface.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

KNOWN = ("status", "pause", "resume", "kill", "unkill", "tp", "help")

# Example values in this text are placeholders, not live strategies.
HELP = """Commands (anyone in the configured group can use them):
/status — paper mode, pause/kill overrides, and each strategy row
/pause — block new paper entries (does not close positions)
/resume — clear the pause override
/kill — bot-side kill switch: block new entries, do not close positions
/unkill — clear the bot-side kill switch (the sheet kill_switch still applies if it is ON)
/tp NAME PCT — sell PCT% of the remaining paper position (100 = close it). Example: /tp EXAMPLE 50
/help — this list

This is paper trading only. Nothing is signed or sent.
"""


@dataclass(frozen=True)
class ParsedCommand:
    name: str
    target: Optional[str] = None
    percent: Optional[float] = None
    raw: str = ""


def help_text() -> str:
    return HELP.strip() + "\n"


def parse_command(text: str) -> ParsedCommand:
    raw = (text or "").strip()
    if raw.startswith("/"):
        raw = raw[1:]
    # Telegram may append @BotUsername when several bots share a group.
    parts = raw.split()
    if not parts:
        raise ValueError("empty command")
    name = parts[0].split("@", 1)[0].lower().rstrip(".,")
    if name not in KNOWN:
        raise ValueError(f"unknown command: {name}")
    if name == "tp":
        if len(parts) < 3:
            raise ValueError("usage: /tp NAME PCT   e.g. /tp EXAMPLE 50")
        try:
            percent = float(str(parts[-1]).replace("%", ""))
        except ValueError as exc:
            raise ValueError("take-profit percent must be a number") from exc
        if not (0 < percent <= 100):
            raise ValueError("PCT must be greater than 0 and at most 100")
        target = " ".join(parts[1:-1]).strip()
        if not target:
            raise ValueError("usage: /tp NAME PCT   e.g. /tp EXAMPLE 50")
        return ParsedCommand(name=name, target=target, percent=percent, raw=text)
    # /pause, /resume, /kill, /unkill, /status, and /help are global.
    return ParsedCommand(name=name, raw=text)
