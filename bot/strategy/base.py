"""Public strategy interface.

Implementations of the production entry, exit, and take-profit rules are
intentionally not in this repository. Downstream code should depend only
on this interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Signal(str, Enum):
    HOLD = "hold"
    ENTER = "enter"
    EXIT = "exit"
    TAKE_PROFIT = "take_profit"


@dataclass(frozen=True)
class Position:
    qty: float
    entry_price: float
    remaining_pct: float


@dataclass(frozen=True)
class MarketContext:
    """Snapshot handed to a strategy on each evaluation.

    Indicator values are whatever the configured IndicatorFeed returned.
    This snapshot does not encode how those values were built.
    """
    price: Optional[float]
    indicator: Optional[float]
    now_ts: float


@dataclass(frozen=True)
class Decision:
    signal: Signal
    reason: str
    close_pct: Optional[float] = None  # used with TAKE_PROFIT; 1-100 of original size


class Strategy(ABC):
    """Decide whether to enter, exit, take profit, or hold.

    A concrete implementation must not sign or send transactions. The engine
    is responsible for quoting and (in paper mode) simulating a fill.
    """

    name: str = "strategy"

    @abstractmethod
    def evaluate(
        self,
        context: MarketContext,
        position: Optional[Position],
        params: dict,
    ) -> Decision:
        raise NotImplementedError
