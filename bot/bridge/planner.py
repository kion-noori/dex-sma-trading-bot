"""Auto-bridge planner interface.

When a fill would need funds on another chain, a planner compares supported
routes (for example Relay or Across) and returns the cheaper one. The public
snapshot only defines the interface and a trivial same-chain no-op.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class BridgePlan:
    needed: bool
    source_chain: str
    dest_chain: str
    amount_usd: float
    route: Optional[str]
    fee_usd: Optional[float]
    note: str


class BridgePlanner(ABC):
    @abstractmethod
    def plan(self, source_chain: str, dest_chain: str, amount_usd: float) -> BridgePlan:
        raise NotImplementedError


class CheapestRoutePlanner(BridgePlanner):
    """Public stand-in: same-chain transfers are a no-op; cross-chain is planned later."""

    def plan(self, source_chain: str, dest_chain: str, amount_usd: float) -> BridgePlan:
        if source_chain == dest_chain or amount_usd <= 0:
            return BridgePlan(
                needed=False,
                source_chain=source_chain,
                dest_chain=dest_chain,
                amount_usd=amount_usd,
                route=None,
                fee_usd=0.0,
                note="no bridge required",
            )
        return BridgePlan(
            needed=True,
            source_chain=source_chain,
            dest_chain=dest_chain,
            amount_usd=amount_usd,
            route=None,
            fee_usd=None,
            note="cross-chain auto-bridge is planned; route comparison is not in this snapshot",
        )
