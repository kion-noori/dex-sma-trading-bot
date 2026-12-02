"""Indicator feed interface.

How bars are aligned and how a moving average is computed is proprietary
and is not included here. Public code can still type against this interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class IndicatorReading:
    value: Optional[float]
    bars_available: int
    note: str


class IndicatorFeed(ABC):
    @abstractmethod
    def read(
        self,
        chain: str,
        pool: str,
        timeframe: str,
        period: int,
        live_price: Optional[float],
    ) -> IndicatorReading:
        raise NotImplementedError


class NullIndicatorFeed(IndicatorFeed):
    """Placeholder used by the public engine: always returns no value."""

    def read(
        self,
        chain: str,
        pool: str,
        timeframe: str,
        period: int,
        live_price: Optional[float],
    ) -> IndicatorReading:
        return IndicatorReading(value=None, bars_available=0, note="indicator feed not configured")


class ProprietaryIndicatorFeed(IndicatorFeed):
    """Swap-in point for the private moving-average implementation."""

    def read(
        self,
        chain: str,
        pool: str,
        timeframe: str,
        period: int,
        live_price: Optional[float],
    ) -> IndicatorReading:
        raise NotImplementedError(
            "The candle-alignment and moving-average method is proprietary "
            "and is not included in this public repository."
        )
