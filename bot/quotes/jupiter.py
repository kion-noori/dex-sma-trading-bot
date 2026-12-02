"""Solana quotes via the public Jupiter quote API. Read-only."""
from __future__ import annotations

from bot import net

from .base import Quote


class JupiterAdapter:
    chain = "solana"
    endpoint = "https://lite-api.jup.ag/swap/v1/quote"

    def __init__(self, client=None):
        self.client = client or net

    def quote(
        self,
        token_in: str,
        token_out: str,
        amount_in_units: int,
        slippage_bps: int = 50,
    ) -> Quote:
        url = (
            f"{self.endpoint}?inputMint={token_in}&outputMint={token_out}"
            f"&amount={int(amount_in_units)}&slippageBps={slippage_bps}"
        )
        data = self.client.get_json(url)
        if "outAmount" not in data:
            raise RuntimeError(f"Jupiter quote failed: {str(data)[:200]}")
        labels = "+".join(
            dict.fromkeys(
                step.get("swapInfo", {}).get("label", "?")
                for step in data.get("routePlan", [])
            )
        )
        impact = float(data.get("priceImpactPct") or 0) * 100
        return Quote(
            out_units=int(data["outAmount"]),
            price_impact_pct=impact,
            gas_usd=0.0,
            route="Jupiter" + (f":{labels}" if labels else ""),
        )
