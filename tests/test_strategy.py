import unittest

from bot.strategy import (
    BuyNeverStrategy,
    MarketContext,
    Position,
    ProprietaryStrategy,
    Signal,
)


CTX = MarketContext(price=1.25, indicator=1.00, now_ts=0)


class StrategyTests(unittest.TestCase):
    def test_buy_never_holds_without_position(self):
        d = BuyNeverStrategy().evaluate(CTX, None, {})
        self.assertEqual(d.signal, Signal.HOLD)
        self.assertIn("does not enter", d.reason)

    def test_buy_never_holds_open_position(self):
        pos = Position(qty=10, entry_price=1.0, remaining_pct=100)
        d = BuyNeverStrategy().evaluate(CTX, pos, {})
        self.assertEqual(d.signal, Signal.HOLD)

    def test_proprietary_is_stubbed(self):
        with self.assertRaises(NotImplementedError) as cm:
            ProprietaryStrategy().evaluate(CTX, None, {})
        msg = str(cm.exception).lower()
        self.assertIn("proprietary", msg)
        self.assertIn("not included", msg)


if __name__ == "__main__":
    unittest.main()
