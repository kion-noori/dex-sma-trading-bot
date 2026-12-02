"""Append-only CSV of paper fills and skips."""
from __future__ import annotations

import csv
from pathlib import Path

COLUMNS = [
    "time",
    "row",
    "name",
    "chain",
    "action",
    "signal_price",
    "indicator",
    "fill_price",
    "qty",
    "usd",
    "price_impact_pct",
    "gas_usd",
    "route",
    "note",
]


class TradeLog:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            with self.path.open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(COLUMNS)

    def append(self, record: dict) -> None:
        row = [record.get(col, "") for col in COLUMNS]
        with self.path.open("a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(row)
