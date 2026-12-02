import unittest

from bot.sheet.schema import (
    StrategyRow,
    TakeProfitSlot,
    parse_settings,
    parse_strategies,
    validate_row,
)


class SettingsTests(unittest.TestCase):
    def test_defaults_and_paper_mode(self):
        s = parse_settings({})
        self.assertTrue(s.is_paper)
        self.assertFalse(s.kill_switch_on)
        self.assertEqual(s.default_max_slippage_pct, 0.5)

    def test_token_like_keys_are_dropped(self):
        s = parse_settings({
            "trading_mode": "Paper",
            "telegram_bot_token": "abc",
            "private_key": "nope",
            "mnemonic": "nope",
            "seed_phrase": "nope",
            "kill_switch": "ON",
        })
        self.assertTrue(s.kill_switch_on)
        self.assertNotIn("telegram_bot_token", s.extra)
        self.assertNotIn("private_key", s.extra)
        dumped = str(s)
        self.assertNotIn("abc", dumped)
        self.assertNotIn("nope", dumped)


class StrategySchemaTests(unittest.TestCase):
    def test_parse_and_validate_ok(self):
        rows = parse_strategies([{
            "status": "Enabled",
            "strategy_name": "demo",
            "contract_address": "TOKEN",
            "chart_url": "https://dexscreener.com/solana/PAIR",
            "pair_address": "PAIR",
            "direction": "long",
            "entry_timeframe": "1h",
            "entry_ma_period": "50",
            "position_size_usd": "$100",
            "max_attempts": "3",
            "leverage": "1",
            "tp1_type": "percentage",
            "tp1_profit_pct": "20",
            "tp1_close_pct": "50",
        }])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].direction, "LONG")
        self.assertEqual(validate_row(rows[0]), [])

    def test_blank_row_skipped(self):
        rows = parse_strategies([{"status": "Enabled", "strategy_name": "x"}])
        self.assertEqual(rows, [])

    def test_leverage_and_short_rejected(self):
        row = StrategyRow(
            row=2, status="Enabled", strategy_name="x", contract_address="T",
            chart_url="", pair_address="P", direction="SHORT", entry_timeframe="1h",
            entry_ma_period=50, position_size_usd=100, max_attempts=3, leverage=2,
            take_profits=[TakeProfitSlot(1, "percentage", profit_pct=10, close_pct=100)],
        )
        problems = validate_row(row)
        self.assertTrue(any("LONG" in p for p in problems))
        self.assertTrue(any("leverage" in p for p in problems))

    def test_close_pct_cannot_exceed_100(self):
        row = StrategyRow(
            row=2, status="Enabled", strategy_name="x", contract_address="T",
            chart_url="", pair_address="P", direction="LONG", entry_timeframe="1h",
            entry_ma_period=50, position_size_usd=100, max_attempts=3, leverage=1,
            take_profits=[
                TakeProfitSlot(1, "percentage", profit_pct=10, close_pct=60),
                TakeProfitSlot(2, "percentage", profit_pct=20, close_pct=60),
            ],
        )
        self.assertTrue(any("over 100" in p for p in validate_row(row)))


if __name__ == "__main__":
    unittest.main()
