import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bot.app import Engine, _guess_chain_and_pair
from bot.feeds import NullIndicatorFeed
from bot.sheet import ConfigLoader
from bot.sheet.schema import StrategyRow
from bot.strategy import BuyNeverStrategy, Signal


class FakePriceFeed:
    def __init__(self, px=1.25):
        self.px = px
        self.polled = []

    def price(self, chain, pair):
        return self.px

    def poll(self, items):
        self.polled.extend(list(items))


class EngineLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        # Point runtime paths at the temp dir so tests never touch a real state/logs folder.
        self.patches = [
            patch("bot.app.STATE_FILE", root / "state.json"),
            patch("bot.app.STATUS_JSON", root / "status.json"),
            patch("bot.app.STATUS_TXT", root / "status.txt"),
            patch("bot.app.TRADES_CSV", root / "trades.csv"),
            patch("bot.app.ALERTS_LOG", root / "alerts.log"),
            patch("bot.app.BOT_LOG", root / "bot.log"),
            patch("bot.app.ensure_runtime_dirs", lambda: None),
            patch("bot.paths.STATE_DIR", root),
            patch("bot.paths.LOG_DIR", root),
        ]
        for p in self.patches:
            p.start()
        self.root = root
        # also set env so paths module stay unused
        os.environ["BOT_STATE_DIR"] = str(root)
        os.environ["BOT_LOG_DIR"] = str(root)

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def _engine(self):
        fixtures = Path(__file__).parent / "fixtures"
        loader = ConfigLoader(
            sheet_id="",
            strategies_path=fixtures / "strategies.csv",
            settings_path=fixtures / "settings.yaml",
        )
        return Engine(
            loader=loader,
            strategy=BuyNeverStrategy(),
            price_feed=FakePriceFeed(1.25),
            indicator_feed=NullIndicatorFeed(),
            poll_s=1,
            sheet_s=0,
        )

    def test_loop_watches_and_never_enters(self):
        engine = self._engine()
        status = engine.loop_once()
        self.assertEqual(status["mode"], "Paper")
        self.assertEqual(status["strategy_name"], "buy-never")
        self.assertEqual(len(status["rows"]), 1)
        view = status["rows"][0]
        self.assertEqual(view["name"], "demo-sol")
        self.assertIn(Signal.HOLD.value, view["run"])
        self.assertIn("does not enter", view["run"])
        self.assertIsNone(view["position"])
        rec = engine.store.row(view["row"])
        self.assertIsNone(rec.get("position"))
        self.assertTrue((self.root / "status.json").exists())
        self.assertTrue((self.root / "state.json").exists())
        self.assertTrue(engine.price_feed.polled)

    def test_guess_chain_from_chart_url(self):
        row = StrategyRow(
            row=2, status="Enabled", strategy_name="d", contract_address="T",
            chart_url="https://dexscreener.com/base/0xabcde", pair_address="",
            direction="LONG", entry_timeframe="1h", entry_ma_period=50,
            position_size_usd=100, max_attempts=3, leverage=1,
        )
        chain, pair = _guess_chain_and_pair(row)
        self.assertEqual(chain, "base")
        self.assertEqual(pair, "0xabcde")


if __name__ == "__main__":
    unittest.main()
