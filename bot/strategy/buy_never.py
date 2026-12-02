"""Trivial public example: watch the market, never enter a position."""
from __future__ import annotations

from typing import Optional

from .base import Decision, MarketContext, Position, Signal, Strategy


class BuyNeverStrategy(Strategy):
    """Safe default for this public snapshot. Always returns HOLD."""

    name = "buy-never"

    def evaluate(
        self,
        context: MarketContext,
        position: Optional[Position],
        params: dict,
    ) -> Decision:
        if position is not None:
            return Decision(Signal.HOLD, "buy-never holds an already-open position")
        return Decision(Signal.HOLD, "buy-never example strategy does not enter")
