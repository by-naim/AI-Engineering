import re
import unittest
from unittest.mock import Mock

from automation.telegram_commands import command_list, help_text, register_commands
from automation.telegram_delivery import TelegramError


class TelegramCommandsTests(unittest.TestCase):
    def test_catalog_has_valid_commands_and_localized_help(self):
        bn, en = command_list(), command_list("en")
        self.assertEqual(len(bn), 32)
        self.assertEqual([c["command"] for c in bn], [c["command"] for c in en])
        self.assertEqual(len({c["command"] for c in bn}), len(bn))
        for locale, commands in (("bn", bn), ("en", en)):
            for command in commands:
                self.assertRegex(command["command"], r"^[a-z0-9_]{1,32}$")
                self.assertTrue(1 <= len(command["description"]) <= 256)
                self.assertIn("/" + command["command"], help_text(locale))
                self.assertIn(command["description"], help_text(locale))
                self.assertEqual(bool(re.search(r"[\u0980-\u09ff]", command["description"])), locale == "bn")
        self.assertIn("/language bn|en", help_text())
        self.assertIn("/return [list|TOPIC]", help_text())

    def test_registration_only_on_explicit_call_and_sets_all_locales(self):
        client = Mock()
        client._call.return_value = True
        client._call.assert_not_called()
        self.assertEqual(register_commands(client), ("default", "bn", "en"))
        requests = [record.args for record in client._call.call_args_list]
        self.assertEqual(requests, [
            ("setMyCommands", {"commands": command_list()}),
            ("setMyCommands", {"language_code": "bn", "commands": command_list()}),
            ("setMyCommands", {"language_code": "en", "commands": command_list("en")}),
        ])

    def test_registration_does_not_report_unconfirmed_locale(self):
        client = Mock()
        client._call.side_effect = [True, False]
        with self.assertRaisesRegex(TelegramError, r"registration for bn"):
            register_commands(client)
        self.assertEqual(client._call.call_count, 2)
