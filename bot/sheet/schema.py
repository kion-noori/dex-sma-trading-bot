"""Config schema using generic column names (not a private spreadsheet layout)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


KNOWN_TIMEFRAMES = {
    "1m", "5m", "15m", "30m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w", "1M",
}

TP_TYPES = {"percentage", "moving_average"}


def _num(raw: object) -> Optional[float]:
    if raw is None:
        return None
    text = str(raw).replace("$", "").replace(",", "").replace("%", "").strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _str(raw: object) -> str:
    return str(raw or "").strip()


@dataclass
class TakeProfitSlot:
    slot: int
    type: str
    profit_pct: Optional[float] = None
    ma_timeframe: str = ""
    ma_period: Optional[float] = None
    close_pct: Optional[float] = None

    def is_empty(self) -> bool:
        return not (
            self.type
            or self.profit_pct is not None
            or self.ma_timeframe
            or self.ma_period is not None
            or self.close_pct is not None
        )


@dataclass
class StrategyRow:
    row: int
    status: str
    strategy_name: str
    contract_address: str
    chart_url: str
    pair_address: str
    direction: str
    entry_timeframe: str
    entry_ma_period: Optional[float]
    position_size_usd: Optional[float]
    max_attempts: Optional[float]
    leverage: Optional[float]
    take_profits: list[TakeProfitSlot] = field(default_factory=list)
    max_slippage_pct: Optional[float] = None
    max_basis_pct: Optional[float] = None
    reset_attempts: str = "NO"
    notes: str = ""


@dataclass
class Settings:
    trading_mode: str = "Paper"
    kill_switch: str = "OFF"
    telegram_alerts_enabled: bool = True
    telegram_chat_id: str = ""
    default_max_slippage_pct: float = 0.5
    solana_gas_reserve: str = ""
    ethereum_gas_reserve: str = ""
    l2_gas_reserve: str = ""
    eth_max_gas_usd: Optional[float] = None
    extra: dict = field(default_factory=dict)

    @property
    def is_paper(self) -> bool:
        return self.trading_mode.strip().lower() == "paper"

    @property
    def kill_switch_on(self) -> bool:
        return self.kill_switch.strip().upper() in {"ON", "TRUE", "YES", "1"}


def parse_settings(mapping: dict) -> Settings:
    """Parse a key/value settings table. A token-like key is dropped, never stored."""
    clean = {str(k).strip(): str(v).strip() for k, v in mapping.items() if str(k).strip()}
    for banned in ("telegram_bot_token", "bot_token", "private_key", "mnemonic", "seed_phrase"):
        clean.pop(banned, None)
    enabled = clean.get("telegram_alerts_enabled", "TRUE")
    return Settings(
        trading_mode=clean.get("trading_mode", "Paper") or "Paper",
        kill_switch=clean.get("kill_switch", "OFF") or "OFF",
        telegram_alerts_enabled=enabled.upper() in {"TRUE", "YES", "ON", "1"},
        telegram_chat_id=clean.get("telegram_chat_id", ""),
        default_max_slippage_pct=_num(clean.get("default_max_slippage_pct")) or 0.5,
        solana_gas_reserve=clean.get("solana_gas_reserve", ""),
        ethereum_gas_reserve=clean.get("ethereum_gas_reserve", ""),
        l2_gas_reserve=clean.get("l2_gas_reserve", ""),
        eth_max_gas_usd=_num(clean.get("eth_max_gas_usd")),
        extra={k: v for k, v in clean.items() if k not in {
            "trading_mode", "kill_switch", "telegram_alerts_enabled", "telegram_chat_id",
            "default_max_slippage_pct", "solana_gas_reserve", "ethereum_gas_reserve",
            "l2_gas_reserve", "eth_max_gas_usd",
        }},
    )


def _slot_from_row(data: dict, slot: int) -> TakeProfitSlot:
    prefix = f"tp{slot}_"
    return TakeProfitSlot(
        slot=slot,
        type=_str(data.get(prefix + "type")).lower(),
        profit_pct=_num(data.get(prefix + "profit_pct")),
        ma_timeframe=_str(data.get(prefix + "ma_timeframe")),
        ma_period=_num(data.get(prefix + "ma_period")),
        close_pct=_num(data.get(prefix + "close_pct")),
    )


def parse_strategy_row(data: dict, row_number: int) -> Optional[StrategyRow]:
    if not any(_str(data.get(k)) for k in ("contract_address", "chart_url", "pair_address")):
        return None
    tps = []
    for slot in range(1, 6):
        item = _slot_from_row(data, slot)
        if not item.is_empty():
            tps.append(item)
    return StrategyRow(
        row=row_number,
        status=_str(data.get("status")),
        strategy_name=_str(data.get("strategy_name")),
        contract_address=_str(data.get("contract_address")),
        chart_url=_str(data.get("chart_url")),
        pair_address=_str(data.get("pair_address")),
        direction=_str(data.get("direction")).upper(),
        entry_timeframe=_str(data.get("entry_timeframe")),
        entry_ma_period=_num(data.get("entry_ma_period")),
        position_size_usd=_num(data.get("position_size_usd")),
        max_attempts=_num(data.get("max_attempts")),
        leverage=_num(data.get("leverage")),
        take_profits=tps,
        max_slippage_pct=_num(data.get("max_slippage_pct")),
        max_basis_pct=_num(data.get("max_basis_pct")),
        reset_attempts=_str(data.get("reset_attempts")).upper() or "NO",
        notes=_str(data.get("notes")),
    )


def parse_strategies(rows: list[dict], start_row: int = 2) -> list[StrategyRow]:
    out: list[StrategyRow] = []
    for i, data in enumerate(rows, start=start_row):
        parsed = parse_strategy_row(data, i)
        if parsed is not None:
            out.append(parsed)
    return out


def validate_row(row: StrategyRow) -> list[str]:
    """Structural checks only — not the private trading rules."""
    problems: list[str] = []
    if row.direction and row.direction != "LONG":
        problems.append(f"direction {row.direction!r}: v1 supports spot LONG only")
    if row.entry_timeframe and row.entry_timeframe not in KNOWN_TIMEFRAMES:
        problems.append(f"entry_timeframe {row.entry_timeframe!r} is not recognised")
    for attr, label in (
        ("entry_ma_period", "entry_ma_period"),
        ("position_size_usd", "position_size_usd"),
        ("max_attempts", "max_attempts"),
    ):
        value = getattr(row, attr)
        if value is None or value <= 0:
            problems.append(f"{label} must be a positive number")
    if row.leverage is not None and row.leverage != 1:
        problems.append("leverage must be 1 in v1 (spot only)")
    close_total = 0.0
    for tp in row.take_profits:
        label = f"tp{tp.slot}"
        if tp.type not in TP_TYPES:
            problems.append(f"{label}: type must be percentage or moving_average")
            continue
        if tp.close_pct is None or not (0 < tp.close_pct <= 100):
            problems.append(f"{label}: close_pct must be in 1–100")
        else:
            close_total += tp.close_pct
        if tp.type == "percentage" and (tp.profit_pct is None or tp.profit_pct <= 0):
            problems.append(f"{label}: percentage type needs profit_pct")
        if tp.type == "moving_average":
            if tp.ma_timeframe not in KNOWN_TIMEFRAMES or tp.ma_period is None or tp.ma_period <= 0:
                problems.append(f"{label}: moving_average type needs ma_timeframe and ma_period")
    if close_total > 100:
        problems.append(f"take-profit close_pct values add to {close_total:g} (over 100)")
    return problems
