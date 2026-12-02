"""Paper engine loop: reload config, poll prices, ask the strategy, persist state.

This module does not contain entry, exit, or take-profit rules. In this public
snapshot the default strategy is BuyNever, so the process watches rows and
never opens a position. Live execution (key loading, signing, sending) is
intentionally absent.
"""
from __future__ import annotations

import time
import traceback
from typing import Optional

from bot.bridge import BridgePlanner, CheapestRoutePlanner
from bot.feeds import (
    DexScreenerPriceFeed,
    IndicatorFeed,
    NullIndicatorFeed,
    PriceFeed,
)
from bot.logging import AlertSink, BotLog, TradeLog
from bot.paths import (
    ALERTS_LOG,
    BOT_LOG,
    STATE_FILE,
    STATUS_JSON,
    STATUS_TXT,
    TRADES_CSV,
    ensure_runtime_dirs,
)
from bot.quotes import QuoteRegistry
from bot.sheet import ConfigLoader, Settings, StrategyRow, validate_row
from bot.store import StateStore, write_status
from bot.strategy import BuyNeverStrategy, MarketContext, Strategy

POLL_S = 20
SHEET_S = 60


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S %Z")


def _fmt(value: Optional[float], digits: int = 6) -> str:
    return "n/a" if value is None else f"{value:.{digits}g}"


class Engine:
    def __init__(
        self,
        loader: Optional[ConfigLoader] = None,
        strategy: Optional[Strategy] = None,
        price_feed: Optional[PriceFeed] = None,
        indicator_feed: Optional[IndicatorFeed] = None,
        quotes: Optional[QuoteRegistry] = None,
        bridge: Optional[BridgePlanner] = None,
        poll_s: float = POLL_S,
        sheet_s: float = SHEET_S,
    ):
        ensure_runtime_dirs()
        self.loader = loader or ConfigLoader()
        self.strategy = strategy or BuyNeverStrategy()
        self.price_feed = price_feed or DexScreenerPriceFeed()
        self.indicator_feed = indicator_feed or NullIndicatorFeed()
        self.quotes = quotes or QuoteRegistry()
        self.bridge = bridge or CheapestRoutePlanner()
        self.poll_s = poll_s
        self.sheet_s = sheet_s
        self.log = BotLog(BOT_LOG)
        self.alerts = AlertSink(ALERTS_LOG)
        self.trades = TradeLog(TRADES_CSV)
        self.store = StateStore(STATE_FILE)
        self.store.load()
        self.settings = Settings()
        self.rows: list[StrategyRow] = []
        self.last_sheet = 0.0
        self.sheet_err: Optional[str] = None
        self.log.write(f"engine start (PAPER ONLY) strategy={self.strategy.name}")

    def _alert(self, text: str) -> None:
        self.log.write("ALERT " + text)
        self.alerts.emit(
            text,
            chat_id=self.settings.telegram_chat_id or None,
            enabled=self.settings.telegram_alerts_enabled,
        )

    def reload_config(self, force: bool = False) -> None:
        if not force and time.time() - self.last_sheet < self.sheet_s:
            return
        self.last_sheet = time.time()
        try:
            settings, rows = self.loader.load()
            if self.sheet_err:
                self._alert("Config readable again.")
            self.settings, self.rows, self.sheet_err = settings, rows, None
        except Exception as exc:
            if not self.sheet_err:
                self._alert(f"Cannot read config ({exc}); keeping last config.")
            self.sheet_err = str(exc)
            self.log.write(f"config read failed: {exc}")

    def _view_row(self, row: StrategyRow) -> dict:
        problems = validate_row(row)
        chain, pair = _guess_chain_and_pair(row)
        price = self.price_feed.price(chain, pair) if chain and pair else None
        reading = self.indicator_feed.read(
            chain or "",
            pair or "",
            row.entry_timeframe,
            int(row.entry_ma_period or 0) or 0,
            price,
        )
        context = MarketContext(price=price, indicator=reading.value, now_ts=time.time())
        record = self.store.row(row.row)
        position = None  # public snapshot never opens a position
        decision = self.strategy.evaluate(context, position, {"name": row.strategy_name})
        record["last_signal"] = decision.signal.value
        record["last_reason"] = decision.reason
        run = f"{row.status or 'unset'} | {decision.signal.value}: {decision.reason}"
        if not self.settings.is_paper:
            run += " | live mode is not enabled in this snapshot"
        if self.settings.kill_switch_on:
            run += " | kill switch ON (entries blocked)"
        return {
            "row": row.row,
            "name": row.strategy_name,
            "run": run,
            "price": _fmt(price),
            "indicator": _fmt(reading.value),
            "data": reading.note,
            "problems": problems,
            "position": record.get("position"),
            "chain": chain,
            "pair": pair,
        }

    def loop_once(self) -> dict:
        self.reload_config()
        items = []
        for row in self.rows:
            chain, pair = _guess_chain_and_pair(row)
            if chain and pair:
                items.append((chain, pair))
        try:
            self.price_feed.poll(items)
        except Exception as exc:
            self.log.write(f"price poll failed: {exc}")
        views = []
        for row in self.rows:
            try:
                views.append(self._view_row(row))
            except Exception as exc:
                self.log.write(f"row {row.row} error: {exc}\n{traceback.format_exc()}")
                views.append({"row": row.row, "name": row.strategy_name, "run": f"error: {exc}"})
        self.store.data["last_loop"] = _now()
        self.store.save()
        status = {
            "updated": _now(),
            "mode": self.settings.trading_mode,
            "kill_switch": self.settings.kill_switch,
            "strategy_name": self.strategy.name,
            "sheet_error": self.sheet_err,
            "rows": views,
        }
        write_status(STATUS_JSON, STATUS_TXT, status)
        return status

    def run(self) -> None:
        while True:
            started = time.time()
            try:
                self.loop_once()
            except Exception as exc:
                self.log.write(f"loop error: {exc}\n{traceback.format_exc()}")
            time.sleep(max(1.0, self.poll_s - (time.time() - started)))


def _guess_chain_and_pair(row: StrategyRow) -> tuple[Optional[str], Optional[str]]:
    """Extract a chain slug and pair address from a public chart URL when present."""
    chain = None
    pair = row.pair_address or None
    url = row.chart_url.lower()
    marker = "dexscreener.com/"
    if marker in url:
        rest = url.split(marker, 1)[1].strip("/").split("/")
        if len(rest) >= 2:
            chain = rest[0]
            if not pair:
                pair = rest[1].split("?")[0]
    return chain, pair
