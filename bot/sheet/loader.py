"""Load settings and strategies from a local CSV/YAML-like file, or a Google Sheet.

A sheet ID is never hardcoded. Set CONFIG_SHEET_ID in the environment to use
the spreadsheet's public CSV export (read-only, no credentials).
"""
from __future__ import annotations

import csv
import io
import os
from pathlib import Path
from typing import Optional

from bot import net
from bot.paths import EXAMPLES_DIR

from .schema import Settings, StrategyRow, parse_settings, parse_strategies


def _read_csv_table(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text)))


def _rows_as_dicts(table: list[list[str]]) -> list[dict]:
    if not table:
        return []
    header = [h.strip() for h in table[0]]
    out = []
    for raw in table[1:]:
        raw = raw + [""] * (len(header) - len(raw))
        out.append({header[i]: raw[i] for i in range(len(header))})
    return out


def _settings_from_kv_table(table: list[list[str]]) -> dict:
    mapping = {}
    for row in table:
        if len(row) >= 2 and row[0].strip():
            key = row[0].strip()
            # Skip section headings and comments.
            if key.startswith("#") or " " in key:
                continue
            mapping[key] = row[1].strip()
    return mapping


def _settings_from_simple_yaml(text: str) -> dict:
    """Tiny KEY: value reader — enough for the example settings file, not a YAML parser."""
    mapping = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        if not key or " " in key:
            continue
        mapping[key] = value.strip().strip('"').strip("'")
    return mapping


def load_local(
    strategies_path: Path,
    settings_path: Path,
) -> tuple[Settings, list[StrategyRow]]:
    strat_text = strategies_path.read_text(encoding="utf-8")
    settings_text = settings_path.read_text(encoding="utf-8")
    if settings_path.suffix.lower() in {".yaml", ".yml"}:
        mapping = _settings_from_simple_yaml(settings_text)
    else:
        mapping = _settings_from_kv_table(_read_csv_table(settings_text))
    strategies = parse_strategies(_rows_as_dicts(_read_csv_table(strat_text)), start_row=2)
    return parse_settings(mapping), strategies


class ConfigLoader:
    def __init__(
        self,
        sheet_id: Optional[str] = None,
        strategies_gid: Optional[str] = None,
        settings_gid: Optional[str] = None,
        strategies_path: Optional[Path] = None,
        settings_path: Optional[Path] = None,
        client=None,
    ):
        self.sheet_id = sheet_id or os.environ.get("CONFIG_SHEET_ID") or ""
        self.strategies_gid = strategies_gid or os.environ.get("CONFIG_STRATEGIES_GID") or ""
        self.settings_gid = settings_gid or os.environ.get("CONFIG_SETTINGS_GID") or ""
        self.strategies_path = strategies_path or EXAMPLES_DIR / "strategies.example.csv"
        self.settings_path = settings_path or EXAMPLES_DIR / "settings.example.yaml"
        self.client = client or net

    def load(self) -> tuple[Settings, list[StrategyRow]]:
        if self.sheet_id:
            return self._load_sheet()
        return load_local(self.strategies_path, self.settings_path)

    def _load_sheet(self) -> tuple[Settings, list[StrategyRow]]:
        if not (self.strategies_gid and self.settings_gid):
            raise RuntimeError("CONFIG_STRATEGIES_GID and CONFIG_SETTINGS_GID are required with CONFIG_SHEET_ID")
        settings_table = self._export(self.settings_gid)
        strat_table = self._export(self.strategies_gid)
        settings = parse_settings(_settings_from_kv_table(settings_table))
        strategies = parse_strategies(_rows_as_dicts(strat_table), start_row=2)
        return settings, strategies

    def _export(self, gid: str) -> list[list[str]]:
        url = f"https://docs.google.com/spreadsheets/d/{self.sheet_id}/export?format=csv&gid={gid}"
        return _read_csv_table(self.client.get_text(url))
