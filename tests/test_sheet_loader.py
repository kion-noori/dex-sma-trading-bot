import unittest
from pathlib import Path

from bot.sheet.loader import ConfigLoader, load_local

FIX = Path(__file__).parent / "fixtures"


class LoaderTests(unittest.TestCase):
    def test_load_local_csv_and_yaml(self):
        settings, rows = load_local(FIX / "strategies.csv", FIX / "settings.yaml")
        self.assertTrue(settings.is_paper)
        self.assertEqual(settings.telegram_chat_id, "12345")
        self.assertNotIn("telegram_bot_token", settings.extra)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].strategy_name, "demo-sol")
        self.assertEqual(rows[0].entry_timeframe, "1h")
        self.assertEqual(len(rows[0].take_profits), 2)

    def test_loader_defaults_to_local_when_no_sheet_id(self):
        loader = ConfigLoader(
            sheet_id="",
            strategies_path=FIX / "strategies.csv",
            settings_path=FIX / "settings.yaml",
        )
        settings, rows = loader.load()
        self.assertEqual(len(rows), 1)
        self.assertEqual(settings.eth_max_gas_usd, 5)

    def test_sheet_requires_gids(self):
        loader = ConfigLoader(sheet_id="not-a-real-id", strategies_gid="", settings_gid="")
        with self.assertRaises(RuntimeError):
            loader.load()


if __name__ == "__main__":
    unittest.main()
