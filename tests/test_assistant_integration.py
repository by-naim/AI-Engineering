from datetime import datetime
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.assistant import DHAKA, one_delivery, take_update
from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules


class AssistantIntegrationTests(TestCase):
    def test_preview_deliver_and_advance_with_mocked_telegram(self):
        class Client:
            def __init__(self):
                self.messages = []

            def send(self, chat, text):
                self.messages.append((chat, text))
                return len(self.messages)

        with TemporaryDirectory() as temp:
            db = temp + "/local.sqlite3"
            modules = load_modules()
            engine = Engine(db, modules)
            client = Client()
            date = datetime(2027, 1, 2, 19, tzinfo=DHAKA)
            def send(now=date):
                return one_delivery(client, 42, engine, db, "feat/personal-learning-assistant", now=now)
            self.assertEqual(send()["status"], "delivered")
            self.assertIn("Python fundamentals", client.messages[0][1])
            count = len(client.messages)
            self.assertEqual(send()["status"], "delivered")
            self.assertEqual(len(client.messages), count)
            bot = Bot(engine, modules, 42, "feat/personal-learning-assistant")
            bot.command("/quiz")
            for _ in bot.quiz:
                bot.command("/answer", "B" if _.objective else "Work checked against the lesson.")
            bot.command("/assessed", "yes")
            bot.command("/practiced")
            bot.command("/done")
            engine = Engine(db, modules)
            self.assertEqual(engine.current()["topic_id"], "foundations-002")
            self.assertEqual(send()["status"], "conflict")
            self.assertEqual(len(client.messages), count)
            next_day = datetime(2027, 1, 3, 0, 1, tzinfo=DHAKA)
            engine.set_paused(True)
            self.assertEqual(send(next_day)["status"], "paused")
            engine.set_paused(False)
            self.assertEqual(send(next_day)["status"], "delivered")
            self.assertEqual(take_update(db, None), None)
            self.assertTrue(take_update(db, 10))
            self.assertFalse(take_update(db, 10))
            self.assertEqual(take_update(db, None), 11)
