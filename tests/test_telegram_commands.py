import unittest

from bot.telegram import parse_command


class CommandParseTests(unittest.TestCase):
    def test_status_and_kill(self):
        self.assertEqual(parse_command("/status").name, "status")
        self.assertEqual(parse_command("/kill").name, "kill")
        self.assertEqual(parse_command("/unkill").name, "unkill")

    def test_pause_resume_optional_name(self):
        self.assertIsNone(parse_command("/pause").target)
        self.assertEqual(parse_command("/resume demo-sol").target, "demo-sol")
        self.assertEqual(parse_command("/pause my strat").target, "my strat")

    def test_tp_partial(self):
        cmd = parse_command("/tp demo-sol 50")
        self.assertEqual(cmd.name, "tp")
        self.assertEqual(cmd.target, "demo-sol")
        self.assertEqual(cmd.percent, 50)

    def test_tp_strips_bot_suffix_and_percent_sign(self):
        cmd = parse_command("/tp@mybot demo-sol 25%")
        self.assertEqual(cmd.target, "demo-sol")
        self.assertEqual(cmd.percent, 25)

    def test_tp_rejects_bad_percent_and_missing_args(self):
        with self.assertRaises(ValueError):
            parse_command("/tp demo-sol")
        with self.assertRaises(ValueError):
            parse_command("/tp demo-sol 0")
        with self.assertRaises(ValueError):
            parse_command("/tp demo-sol 150")

    def test_unknown_command(self):
        with self.assertRaises(ValueError):
            parse_command("/launch")


if __name__ == "__main__":
    unittest.main()
