"""Chain registry and well-known public stablecoin addresses (not secrets)."""
from __future__ import annotations

from .base import QuoteAdapter
from .jupiter import JupiterAdapter
from .kyberswap import KyberSwapAdapter

# Public, well-known USDC contract addresses used only to size paper quotes in USD.
# These are not operator wallets or private configuration.
USDC = {
    "solana": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    "base": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    "ethereum": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    "arbitrum": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
}

# Robinhood Chain is registered for future quote support; no adapter is wired yet.
SUPPORTED_CHAINS = ("solana", "base", "ethereum", "arbitrum", "robinhood")


def well_known_stablecoins() -> dict[str, str]:
    return dict(USDC)


class QuoteRegistry:
    def __init__(self, adapters: dict[str, QuoteAdapter] | None = None, client=None):
        if adapters is not None:
            self._adapters = adapters
            return
        self._adapters = {
            "solana": JupiterAdapter(client=client),
            "base": KyberSwapAdapter("base", client=client),
            "ethereum": KyberSwapAdapter("ethereum", client=client),
            "arbitrum": KyberSwapAdapter("arbitrum", client=client),
        }

    def for_chain(self, chain: str) -> QuoteAdapter:
        try:
            return self._adapters[chain]
        except KeyError as exc:
            raise RuntimeError(f"no quote adapter registered for chain {chain!r}") from exc

    def has(self, chain: str) -> bool:
        return chain in self._adapters
