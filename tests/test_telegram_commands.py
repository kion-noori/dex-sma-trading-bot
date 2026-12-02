import unittest

from bot.telegram import help_text, parse_command


class CommandParseTests(unittest.TestCase):
    def test_status_pause_kill_help(self):
        for name in ("status", "pause", "resume", "kill", "unkill", "help"):
            self.assertEqual(parse_command(f"/{name}").name, name)
            self.assertIsNone(parse_command(f"/{name}").target)

    def test_help_accepts_bot_mention(self):
        cmd = parse_command("/help@BotUsername")
        self.assertEqual(cmd.name, "help")

    def test_pause_and_kill_are_global(self):
        # Extra words are ignored; these commands are not per-strategy.
        self.assertEqual(parse_command("/pause").name, "pause")
        self.assertIsNone(parse_command("/resume anything").target)
        self.assertIsNone(parse_command("/kill").target)

    def test_tp_partial_and_full(self):
        partial = parse_command("/tp EXAMPLE 50")
        self.assertEqual(partial.name, "tp")
        self.assertEqual(partial.target, "EXAMPLE")
        self.assertEqual(partial.percent, 50)
        full = parse_command("/tp EXAMPLE 100")
        self.assertEqual(full.percent, 100)

    def test_tp_strips_bot_suffix_and_percent_sign(self):
        cmd = parse_command("/tp@BotUsername EXAMPLE 25%")
        self.assertEqual(cmd.target, "EXAMPLE")
        self.assertEqual(cmd.percent, 25)

    def test_tp_rejects_bad_percent_and_missing_args(self):
        with self.assertRaises(ValueError):
            parse_command("/tp EXAMPLE")
        with self.assertRaises(ValueError):
            parse_command("/tp EXAMPLE 0")
        with self.assertRaises(ValueError):
            parse_command("/tp EXAMPLE 150")

    def test_unknown_command(self):
        with self.assertRaises(ValueError):
            parse_command("/launch")

    def test_help_text_lists_final_commands_with_placeholders(self):
        text = help_text()
        for needle in (
            "/status",
            "/pause",
            "/resume",
            "/kill",
            "/unkill",
            "/tp NAME PCT",
            "/tp EXAMPLE 50",
            "/help",
            "does not close positions",
            "sheet kill_switch still applies",
        ):
            self.assertIn(needle, text)
        self.assertIn("/tp EXAMPLE 50", text)
        self.assertNotRegex(text, r"@[A-Za-z0-9_]+bot")


if __name__ == "__main__":
    unittest.main()
