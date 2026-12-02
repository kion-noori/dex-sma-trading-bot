"""Read-only quote interface. Adapters must not build, sign, or send a swap."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass(frozen=True)
class Quote:
    out_units: int
    price_impact_pct: float
    gas_usd: float
    route: str
    fill_price: Optional[float] = None
    qty: Optional[float] = None
    usd: Optional[float] = None


class QuoteAdapter(Protocol):
    chain: str

    def quote(
        self,
        token_in: str,
        token_out: str,
        amount_in_units: int,
        slippage_bps: int = 50,
    ) -> Quote:
        ...
