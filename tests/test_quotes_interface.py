import unittest

from bot.quotes import JupiterAdapter, KyberSwapAdapter, QuoteRegistry, well_known_stablecoins
from bot.quotes.base import Quote


class FakeClient:
    def __init__(self, payload):
        self.payload = payload
        self.urls = []

    def get_json(self, url, headers=None):
        self.urls.append(url)
        return self.payload


class QuoteAdapterTests(unittest.TestCase):
    def test_jupiter_parses_quote(self):
        client = FakeClient({
            "outAmount": "1230000",
            "priceImpactPct": "0.01",
            "routePlan": [{"swapInfo": {"label": "Raydium"}}],
        })
        q = JupiterAdapter(client=client).quote("A", "B", 1_000_000)
        self.assertIsInstance(q, Quote)
        self.assertEqual(q.out_units, 1_230_000)
        self.assertAlmostEqual(q.price_impact_pct, 1.0)
        self.assertIn("Jupiter", q.route)
        self.assertTrue(client.urls[0].startswith("https://lite-api.jup.ag/"))

    def test_kyberswap_parses_quote(self):
        client = FakeClient({
            "code": 0,
            "data": {
                "routeSummary": {
                    "amountOut": "5000000",
                    "amountInUsd": "100",
                    "amountOutUsd": "99",
                    "gasUsd": "0.2",
                    "l1FeeUsd": "0.05",
                }
            },
        })
        q = KyberSwapAdapter("base", client=client).quote("0xIn", "0xOut", 100_0000)
        self.assertEqual(q.out_units, 5_000_000)
        self.assertAlmostEqual(q.price_impact_pct, 1.0)
        self.assertAlmostEqual(q.gas_usd, 0.25)
        self.assertEqual(q.route, "KyberSwap")

    def test_registry_known_chains_and_stables(self):
        reg = QuoteRegistry(adapters={"solana": JupiterAdapter(client=FakeClient({}))})
        self.assertTrue(reg.has("solana"))
        self.assertFalse(reg.has("robinhood"))
        with self.assertRaises(RuntimeError):
            reg.for_chain("robinhood")
        stables = well_known_stablecoins()
        self.assertIn("solana", stables)
        self.assertIn("ethereum", stables)

    def test_jupiter_error_surface(self):
        client = FakeClient({"error": "no route"})
        with self.assertRaises(RuntimeError):
            JupiterAdapter(client=client).quote("A", "B", 1)


if __name__ == "__main__":
    unittest.main()
