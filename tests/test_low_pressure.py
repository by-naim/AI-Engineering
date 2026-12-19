from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.assistant import automatic_delivery
from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences


class Client:
    def __init__(self):
        self.messages = []

    def send(self, chat, text):
        self.messages.append((chat, text))
        return len(self.messages)


class LowPressureTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = folder.name + "/state.sqlite"
        self.modules = load_modules()
        self.now = datetime(2027, 1, 2, 19, tzinfo=DHAKA)
        self.engine = Engine(self.db, self.modules, today=lambda: self.now.date())
        self.prefs = Preferences(self.engine)
        self.prefs.set_language("en")
        self.client = Client()
        self.bot = self.new_bot()

    def new_bot(self):
        return Bot(self.engine, self.modules, 42, "feat/personal-learning-assistant",
                   preferences=self.prefs, now=lambda: self.now)

    def tick(self):
        return automatic_delivery(self.client, 42, self.engine, self.prefs, self.db,
                                  "feat/personal-learning-assistant", now=self.now)["status"]

    def test_no_backlog_after_one_and_seven_days(self):
        self.assertEqual(self.tick(), "skipped")
        self.engine.confirm_practice()
        start = self.engine.current()["topic_id"]
        for days in (1, 7):
            self.now += timedelta(days=days)
            self.assertEqual(self.tick(), "skipped")
            self.assertIn("Python fundamentals", self.bot.command("/today"))
            self.assertEqual(self.engine.current()["topic_id"], start)
            self.assertTrue(self.engine.status()["practice_confirmed"])
        self.assertEqual(self.client.messages, [])

    def test_gentle_once_and_no_catch_up(self):
        self.bot.command("/settings", "gentle 19:00")
        self.assertEqual(self.tick(), "delivered")
        self.assertEqual(len(self.client.messages), 1)
        self.assertLess(len(self.client.messages[0][1]), 200)
        self.engine = Engine(self.db, self.modules)
        self.prefs = Preferences(self.engine)
        self.assertEqual(self.prefs.get()["mode"], "gentle")
        self.assertEqual(self.tick(), "delivered")
        self.assertEqual(len(self.client.messages), 1)
        self.now += timedelta(days=7, hours=1)
        self.assertEqual(self.tick(), "skipped")
        self.now += timedelta(hours=23)
        self.assertEqual(self.tick(), "delivered")
        self.assertEqual(len(self.client.messages), 2)
        self.assertTrue(all("Python fundamentals" in x[1] for x in self.client.messages))

    def test_scheduled_suppression_for_rest_pause_and_snooze(self):
        self.bot.command("/settings", "scheduled 19:00")
        self.bot.command("/rest")
        self.assertIn("Python fundamentals", self.bot.command("/today"))
        self.assertEqual(self.tick(), "skipped")
        self.assertTrue(self.prefs.blocked(self.now))
        self.now += timedelta(days=1)
        self.assertFalse(self.prefs.blocked(self.now))
        self.bot.command("/pause")
        self.assertEqual(self.tick(), "skipped")
        self.engine.confirm_practice()
        self.bot.command("/resume")
        self.assertTrue(self.engine.status()["practice_confirmed"])
        self.bot.command("/snooze", "10m")
        self.assertEqual(self.tick(), "skipped")
        self.now += timedelta(minutes=10)
        self.assertFalse(self.prefs.blocked(self.now.astimezone(DHAKA)))
        self.assertEqual(self.tick(), "delivered")
        self.assertIn("Primary video", self.client.messages[0][1])
        self.assertEqual(self.engine.current()["topic_id"], "foundations-001")

    def test_quiz_and_notification_preferences_survive_restarts(self):
        self.bot.command("/settings", "gentle 19:00")
        first = self.bot.command("/quiz")
        self.assertIn("Question 1/", first)
        self.bot.command("/answer", "B" if self.bot.quiz[0].objective else "My private answer")
        rested = self.bot.command("/rest")
        self.assertIn("Rest day", rested)
        bot = self.new_bot()
        self.assertIn("Question 2/", bot.command("/quiz"))
        self.assertNotIn("My private answer", repr(self.prefs.load_quiz(self.engine.current())))
        self.assertIn("Gentle Reminder", bot.command("/settings"))
        self.assertTrue(self.prefs.blocked(self.now))
        self.assertIn("Question 1/", bot.command("/quiz", "reset"))

    def test_next_requires_mastery_and_does_not_move_on_pause(self):
        with self.assertRaises(ValueError):
            self.bot.command("/next")
        self.bot.command("/pause")
        self.assertEqual(self.engine.current()["topic_id"], "foundations-001")
        self.bot.command("/quiz")
        for q in self.bot.quiz:
            self.bot.command("/answer", "B" if q.objective else "Self-assessed.")
        self.bot.command("/assessed", "yes")
        self.bot.command("/practiced")
        self.assertIn("Completed Python fundamentals", self.bot.command("/next"))
        self.assertEqual(self.engine.current()["topic_id"], "foundations-002")
        self.assertTrue(self.engine.paused())

    def test_weekly_intention_is_displayed_without_a_quota(self):
        self.assertIn("saved", self.bot.command("/settings", "intention 3"))
        self.assertEqual(self.engine.weekly_intention(), 3)
        self.assertNotIn("behind", self.bot.command("/report").lower())
        self.bot.command("/settings", "intention off")
        self.assertIsNone(self.engine.weekly_intention())
