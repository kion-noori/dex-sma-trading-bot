"""Live price feed.

The default implementation reads `priceUsd` from the public DEX Screener
pairs API, which is the last price shown on a pair page. Results are
cached briefly so a poll cycle can share one HTTP batch per chain.
"""
from __future__ import annotations

import time
from typing import Iterable, Optional, Protocol

from bot import net


# Public chain slugs as used by DEX Screener's pairs endpoint.
DS_CHAIN = {
    "solana": "solana",
    "base": "base",
    "ethereum": "ethereum",
    "arbitrum": "arbitrum",
    "robinhood": "robinhood",  # Robinhood Chain; slug may need a registry update
}


class PriceFeed(Protocol):
    def price(self, chain: str, pair: str) -> Optional[float]:
        ...

    def poll(self, items: Iterable[tuple[str, str]]) -> None:
        ...


class DexScreenerPriceFeed:
    def __init__(self, stale_after_s: float = 120.0, client=None):
        self.stale_after_s = stale_after_s
        self.client = client or net
        self._live: dict[tuple[str, str], tuple[float, float]] = {}

    def price(self, chain: str, pair: str) -> Optional[float]:
        rec = self._live.get((chain, pair.lower()))
        if rec is None:
            return None
        ts, px = rec
        if time.time() - ts > self.stale_after_s:
            return None
        return px

    def poll(self, items: Iterable[tuple[str, str]]) -> None:
        by_chain: dict[str, list[str]] = {}
        for chain, pair in items:
            by_chain.setdefault(chain, [])
            key = pair.lower()
            if key not in by_chain[chain]:
                by_chain[chain].append(key)
        now = time.time()
        for chain, pairs in by_chain.items():
            slug = DS_CHAIN.get(chain, chain)
            for found in self._lookup(slug, pairs):
                addr = found.get("pairAddress", "").lower()
                raw = found.get("priceUsd")
                if not addr or raw is None:
                    continue
                try:
                    self._live[(chain, addr)] = (now, float(raw))
                except (TypeError, ValueError):
                    continue

    def _lookup(self, slug: str, addresses: list[str]) -> list[dict]:
        out: list[dict] = []
        for i in range(0, len(addresses), 25):
            chunk = ",".join(addresses[i : i + 25])
            url = f"https://api.dexscreener.com/latest/dex/pairs/{slug}/{chunk}"
            data = self.client.get_json(url)
            out.extend(data.get("pairs") or [])
        return out
