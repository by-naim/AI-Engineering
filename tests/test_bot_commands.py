from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules


class BotCommandsTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        modules = load_modules()
        self.bot = Bot(Engine(temp.name + "/local.sqlite3", modules), modules, 42, "feat/personal-learning-assistant")
        self.bot.preferences.set_language("en")

    def message(self, text, sender=42, chat=42, chat_type="private"):
        return self.bot.handle_update({"message": {"chat": {"id": chat, "type": chat_type},
                                                   "from": {"id": sender}, "text": text}})

    def test_private_chat_only(self):
        self.assertIsNone(self.message("/progress", sender=2))
        self.assertIsNone(self.message("/pause", chat=1))
        self.assertIsNone(self.message("/pause", chat_type="group"))
        self.assertFalse(self.bot.engine.paused())
        self.assertIn("Python fundamentals", self.message("/today"))

    def test_mode_and_pause_preserve_topic(self):
        before = self.bot.engine.current()["topic_id"]
        self.assertIn("Quick Revision", self.message("/mode quick"))
        self.assertIn("paused", self.message("/pause"))
        self.assertTrue(self.bot.engine.paused())
        self.message("/resume")
        self.assertFalse(self.bot.engine.paused())
        self.assertEqual(self.bot.engine.current()["topic_id"], before)

    def test_done_requires_work_then_advances(self):
        self.message("/done")
        self.assertEqual(self.bot.engine.current()["topic_id"], "foundations-001")
        self.message("/quiz")
        for question in self.bot.quiz:
            self.assertIsNotNone(self.message("/answer B" if question.objective else "/answer I tested a realistic case"))
        self.assertIn("recorded", self.message("/assessed yes"))
        self.assertIn("confirmed", self.message("/practiced"))
        self.assertIn("Completed Python fundamentals", self.message("/done"))
        self.assertEqual(self.bot.engine.current()["topic_id"], "foundations-002")
