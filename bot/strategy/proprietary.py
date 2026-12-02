"""Placeholder for the private production strategy.

This module exists so the public architecture can name the swap-in point.
Calling it raises NotImplementedError — the rules are not in this tree.
"""
from __future__ import annotations

from typing import Optional

from .base import Decision, MarketContext, Position, Strategy


class ProprietaryStrategy(Strategy):
    name = "proprietary"

    def evaluate(
        self,
        context: MarketContext,
        position: Optional[Position],
        params: dict,
    ) -> Decision:
        raise NotImplementedError(
            "The production entry, exit, take-profit, attempt, and re-entry "
            "rules are proprietary and are not included in this public repository."
        )
