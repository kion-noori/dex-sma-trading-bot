"""EVM quotes via the KyberSwap aggregator routes API (GET only). Read-only."""
from __future__ import annotations

from bot import net

from .base import Quote


class KyberSwapAdapter:
    def __init__(self, chain: str, client=None):
        self.chain = chain
        self.client = client or net
        self.endpoint = f"https://aggregator-api.kyberswap.com/{chain}/api/v1/routes"

    def quote(
        self,
        token_in: str,
        token_out: str,
        amount_in_units: int,
        slippage_bps: int = 50,
    ) -> Quote:
        del slippage_bps  # route query does not take slippage; kept for interface parity
        url = (
            f"{self.endpoint}?tokenIn={token_in}&tokenOut={token_out}"
            f"&amountIn={int(amount_in_units)}"
        )
        data = self.client.get_json(url, headers={"x-client-id": "dex-sma-trading-bot"})
        if data.get("code") != 0:
            raise RuntimeError(f"KyberSwap quote failed: {str(data)[:200]}")
        summary = data["data"]["routeSummary"]
        amount_in_usd = float(summary.get("amountInUsd") or 0)
        amount_out_usd = float(summary.get("amountOutUsd") or 0)
        impact = ((amount_in_usd - amount_out_usd) / amount_in_usd * 100) if amount_in_usd else 0.0
        gas = float(summary.get("gasUsd") or 0) + float(summary.get("l1FeeUsd") or 0)
        return Quote(
            out_units=int(summary["amountOut"]),
            price_impact_pct=impact,
            gas_usd=gas,
            route="KyberSwap",
        )
