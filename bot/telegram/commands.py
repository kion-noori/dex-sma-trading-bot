"""Parse operator commands. Execution of take-profit / pause against the
private strategy is not implemented in this public snapshot.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


KNOWN = ("status", "pause", "resume", "kill", "unkill", "tp")


@dataclass(frozen=True)
class ParsedCommand:
    name: str
    target: Optional[str] = None
    percent: Optional[float] = None
    raw: str = ""


def parse_command(text: str) -> ParsedCommand:
    raw = (text or "").strip()
    if raw.startswith("/"):
        raw = raw[1:]
    # Telegram may append @botname
    parts = raw.split()
    if not parts:
        raise ValueError("empty command")
    name = parts[0].split("@", 1)[0].lower()
    if name not in KNOWN:
        raise ValueError(f"unknown command: {name}")
    if name == "tp":
        if len(parts) < 3:
            raise ValueError("usage: /tp <name> <percent>")
        try:
            percent = float(str(parts[-1]).replace("%", ""))
        except ValueError as exc:
            raise ValueError("take-profit percent must be a number") from exc
        if not (0 < percent <= 100):
            raise ValueError("take-profit percent must be in 1–100")
        target = " ".join(parts[1:-1]).strip()
        if not target:
            raise ValueError("usage: /tp <name> <percent>")
        return ParsedCommand(name=name, target=target, percent=percent, raw=text)
    target = " ".join(parts[1:]).strip() or None
    return ParsedCommand(name=name, target=target, raw=text)
