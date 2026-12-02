import unittest

from bot.bridge import CheapestRoutePlanner


class BridgePlannerTests(unittest.TestCase):
    def test_same_chain_is_noop(self):
        plan = CheapestRoutePlanner().plan("base", "base", 100)
        self.assertFalse(plan.needed)
        self.assertEqual(plan.fee_usd, 0.0)

    def test_cross_chain_is_flagged_but_not_routed(self):
        plan = CheapestRoutePlanner().plan("base", "solana", 100)
        self.assertTrue(plan.needed)
        self.assertIsNone(plan.route)
        self.assertIn("planned", plan.note.lower())


if __name__ == "__main__":
    unittest.main()
