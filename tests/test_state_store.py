import json
import tempfile
import unittest
from pathlib import Path

from bot.store.state import StateStore
from bot.store.status import write_status


class StateStoreTests(unittest.TestCase):
    def test_round_trip_and_default_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            store = StateStore(path)
            store.load()
            row = store.row(3)
            self.assertEqual(row["phase"], "watching")
            self.assertEqual(row["attempts"], 0)
            row["attempts"] = 2
            store.save()
            again = StateStore(path)
            again.load()
            self.assertEqual(again.row(3)["attempts"], 2)
            # no leftover temp file
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_status_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            js = Path(tmp) / "status.json"
            tx = Path(tmp) / "status.txt"
            write_status(js, tx, {
                "updated": "now",
                "mode": "Paper",
                "kill_switch": "OFF",
                "strategy_name": "buy-never",
                "rows": [{"row": 2, "name": "demo", "run": "hold", "price": "1", "indicator": "n/a"}],
            })
            payload = json.loads(js.read_text())
            self.assertEqual(payload["mode"], "Paper")
            text = tx.read_text()
            self.assertIn("buy-never", text)
            self.assertIn("Row 2 demo", text)


if __name__ == "__main__":
    unittest.main()
