import unittest

from bot.feeds import NullIndicatorFeed, ProprietaryIndicatorFeed


class IndicatorTests(unittest.TestCase):
    def test_null_feed_returns_no_value(self):
        reading = NullIndicatorFeed().read("solana", "PAIR", "1h", 50, 1.0)
        self.assertIsNone(reading.value)
        self.assertEqual(reading.bars_available, 0)

    def test_proprietary_feed_is_stubbed(self):
        with self.assertRaises(NotImplementedError) as cm:
            ProprietaryIndicatorFeed().read("solana", "PAIR", "1h", 50, 1.0)
        self.assertIn("proprietary", str(cm.exception).lower())


if __name__ == "__main__":
    unittest.main()
