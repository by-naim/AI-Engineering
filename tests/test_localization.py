from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from automation.assistant import automatic_delivery
from automation.bot import Bot
from automation.engine import Engine
from automation.evening_followup import send_evening
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences

BENGALI = r"[\u0980-\u09ff]"


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "state.sqlite3"
        self.modules = load_modules()
        self.engine = Engine(self.db, self.modules)
        self.prefs = Preferences(self.engine)

    def bot(self):
        return Bot(Engine(self.db, self.modules), self.modules, 42, "main")

    def test_bengali_default_english_switch_and_restart(self):
        bot = self.bot()
        self.assertEqual(self.prefs.language(), "bn")
        help_text = bot.command("/help")
        self.assertRegex(help_text, BENGALI)
        for command in ("/today", "/language", "/defer", "/return", "/revisit", "/next"):
            self.assertIn(command, help_text)
        lesson = bot.command("/today")
        self.assertRegex(lesson, BENGALI)
        self.assertIn("Python fundamentals", lesson)
        self.assertIn(self.engine.current()["resources"]["primary_video"]["url"], lesson)
        self.assertRegex(bot.command("/report"), BENGALI)
        bot.command("/language", "en")
        self.assertEqual(self.prefs.language(), "en")
        self.assertIn("Python fundamentals", self.bot().command("/today"))
        self.assertNotRegex(self.bot().command("/help"), BENGALI)
        self.bot().command("/language", "bn")
        self.assertRegex(self.bot().command("/help"), BENGALI)

    def test_private_authorization_and_bn_error_messages(self):
        bot = self.bot()
        def update(text, sender=42):
            return {"message": {"chat": {"type": "private", "id": 42},
                                "from": {"id": sender}, "text": text}}
        self.assertIsNone(bot.handle_update(update("/language en", 99)))
        self.assertEqual(self.prefs.language(), "bn")
        blocked = bot.handle_update(update("/next"))
        self.assertRegex(blocked, BENGALI)
        self.assertIn("/practiced", blocked)
        self.assertEqual(self.engine.current()["topic_id"], "foundations-001")
        self.assertIn("/snooze 30m", bot.handle_update(update("/snooze banana")))

    def test_language_change_does_not_touch_existing_state(self):
        self.prefs.set_mode("scheduled", "07:00")
        self.prefs.revision_hints(True)
        self.engine.confirm_practice()
        before = self.prefs.get()
        lesson = self.engine.current()
        self.prefs.save_quiz(lesson, 2, {"1": "B"})
        self.bot().command("/language", "en")
        self.assertEqual(Preferences(Engine(self.db, self.modules)).get(), before)
        self.assertEqual(self.prefs.load_quiz(lesson), (2, {"1": "B"}))
        self.assertTrue(self.engine.status()["practice_confirmed"])

    def test_authored_feedback_does_not_invalidate_old_quiz_fingerprint(self):
        lesson = self.engine.current()
        legacy = deepcopy(lesson["assessment"])
        for item in legacy["objective"]:
            item.pop("explanation_bn", None)
        raw = json.dumps(legacy, sort_keys=True, ensure_ascii=False).encode()
        self.assertEqual(sha256(raw).hexdigest(), self.prefs.fingerprint(lesson))

    def test_morning_and_evening_use_saved_language_and_ledger(self):
        class Client:
            def __init__(self):
                self.messages = []

            def send(self, chat, message):
                self.messages.append((chat, message))
                return len(self.messages)

        client = Client()
        morning = datetime(2027, 1, 7, 7, 1, tzinfo=DHAKA)
        evening = morning.replace(hour=19)
        self.prefs.set_mode("scheduled", "07:00")
        self.assertEqual(automatic_delivery(client, 42, self.engine, self.prefs, self.db, "main", now=morning)["status"],
                         "delivered")
        self.assertRegex(client.messages[0][1], BENGALI)
        before = len(client.messages)
        self.prefs.set_language("en")
        self.prefs.set_coach(False)
        self.assertEqual(send_evening(self.db, evening, lambda: (client, 42)), "delivered")
        self.assertNotRegex(client.messages[-1][1], BENGALI)
        self.assertEqual(send_evening(self.db, evening, lambda: (client, 42)), "delivered")
        self.assertEqual(len(client.messages), before + 1)
