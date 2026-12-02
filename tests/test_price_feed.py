import unittest

from bot.feeds.price import DexScreenerPriceFeed


class FakeClient:
    def __init__(self, payload):
        self.payload = payload
        self.urls = []

    def get_json(self, url, headers=None):
        self.urls.append(url)
        return self.payload


class PriceFeedTests(unittest.TestCase):
    def test_poll_caches_price(self):
        client = FakeClient({
            "pairs": [{"pairAddress": "PAIRADDR111", "priceUsd": "1.25"}],
        })
        feed = DexScreenerPriceFeed(stale_after_s=60, client=client)
        feed.poll([("solana", "PAIRADDR111")])
        self.assertEqual(feed.price("solana", "PAIRADDR111"), 1.25)
        self.assertIn("api.dexscreener.com/latest/dex/pairs/solana/", client.urls[0])

    def test_missing_pair_is_none(self):
        feed = DexScreenerPriceFeed(client=FakeClient({"pairs": []}))
        feed.poll([("base", "0xmissing")])
        self.assertIsNone(feed.price("base", "0xmissing"))


if __name__ == "__main__":
    unittest.main()
