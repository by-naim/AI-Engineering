from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest

from automation.assistant import automatic_delivery, automatic_midday, poll_step
from automation.bot import Bot
from automation.engine import Engine
from automation.evening_followup import send_evening
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences
from automation.telegram_delivery import evening_followup, format_lesson, midday_followup


class Client:
    def __init__(self):
        self.messages = []
        self.queued = []

    def send(self, chat, message):
        self.messages.append(message)
        return len(self.messages)

    def updates(self, *, offset, timeout):
        result, self.queued = self.queued, []
        return result


class FollowupTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "progress.sqlite3"
        self.modules = load_modules()
        self.engine = Engine(self.db, self.modules)
        self.prefs = Preferences(self.engine)
        self.prefs.set_mode("scheduled", "07:00")
        self.t = datetime(2026, 12, 30, 13, 0, tzinfo=DHAKA)
        self.bot = Bot(self.engine, self.modules, 42, "main", preferences=self.prefs, now=lambda: self.t)
        self.bot.command("/goto", "machine-learning-008")
        self.client = Client()

    def midday(self, now=None):
        return automatic_midday(self.client, 42, self.engine, self.prefs, self.db, now=now or self.t)

    def test_three_independent_slots_no_duplicate_or_progress(self):
        morning = self.t.replace(hour=7)
        before = self.engine.status()
        self.assertEqual(automatic_delivery(self.client, 42, self.engine, self.prefs, self.db, "main", now=morning)["status"], "delivered")
        self.assertEqual(self.midday()["status"], "delivered")
        self.assertEqual(self.midday()["status"], "delivered")
        evening = self.t.replace(hour=19)
        self.assertEqual(send_evening(self.db, evening, lambda: (self.client, 42)), "delivered")
        self.assertEqual(send_evening(self.db, evening, lambda: (self.client, 42)), "delivered")
        self.assertEqual(len(self.client.messages), 3)
        self.assertIn("Linear regression", self.client.messages[1])
        self.assertIn("AI", self.client.messages[1])
        self.assertEqual(self.engine.status(), before)
        with sqlite3.connect(self.db) as db:
            self.assertEqual({x[0] for x in db.execute("SELECT day FROM telegram_day")}, {
                "2026-12-30", "2026-12-30-midday", "2026-12-30-evening"
            })

    def test_midday_no_catch_up_or_unsolicited_modes(self):
        self.assertEqual(self.midday(self.t.replace(hour=12))["status"], "skipped")
        self.assertEqual(self.midday(self.t.replace(minute=30))["status"], "skipped")
        for mode, time in (("demand", None), ("gentle", "07:00"), ("scheduled", "09:00")):
            self.prefs.set_mode(mode, time)
            self.assertEqual(self.midday()["status"], "skipped")
        self.prefs.set_mode("scheduled", "07:00")
        self.prefs.rest(self.t)
        self.assertEqual(self.midday()["status"], "skipped")
        self.prefs.resume()
        self.prefs.snooze(self.t, "2h")
        self.assertEqual(self.midday()["status"], "skipped")
        self.prefs.resume()
        self.engine.set_paused(True)
        self.assertEqual(self.midday()["status"], "skipped")
        self.assertFalse(self.client.messages)

    def test_polling_processes_pause_before_midday(self):
        self.client.queued = [{"update_id": 50, "message": {"chat": {"id": 42, "type": "private"},
                              "from": {"id": 42}, "text": "/rest"}}]
        poll_step(self.client, 42, self.bot, self.engine, self.prefs, self.db, "main", None,
                  now=lambda: self.t, followup_attempted={})
        self.assertEqual(len(self.client.messages), 1)
        self.assertTrue(self.prefs.blocked(self.t))

    def test_polling_uses_midday_slot(self):
        attempted = {}
        for _ in range(2):
            poll_step(self.client, 42, self.bot, self.engine, self.prefs, self.db, "main", None,
                      now=lambda: self.t, followup_attempted=attempted)
        self.assertEqual(attempted["midday"], self.t.date())
        self.assertEqual(len(self.client.messages), 1)

    def test_language_and_weekday_variation(self):
        lesson = self.engine.current()
        for lang in ("bn", "en"):
            prompts = [evening_followup(lesson, lang, i) for i in range(7)]
            self.assertEqual(len(set(prompts)), 7)
            self.assertTrue(all(lesson["title"] in x for x in prompts))
            if lang == "bn":
                self.assertTrue(all("সময় না হলে সমস্যা নেই" in x for x in prompts))
                self.assertRegex(midday_followup(lesson, lang), r"[\u0980-\u09ff]")
            else:
                self.assertNotRegex(midday_followup(lesson, lang), r"[\u0980-\u09ff]")
        self.prefs.set_language("en")
        self.assertEqual(self.midday()["status"], "delivered")
        self.assertNotRegex(self.client.messages[0], r"[\u0980-\u09ff]")

    def test_every_ml_lesson_has_diverse_optional_video(self):
        for lesson in dict(self.modules)["machine-learning"]:
            with self.subTest(topic=lesson["topic_id"]):
                r = lesson["resources"]
                self.assertTrue(1 <= len(r["alternative_videos"]) <= 2)
                alternative = r["alternative_videos"][0]
                self.assertNotIn("StatQuest", alternative["creator"])
                self.assertNotEqual(alternative["creator"], r["primary_video"]["creator"])
                self.assertTrue(alternative["verified"])
                self.assertIn(alternative["url"], format_lesson(lesson, "standard", "https://example.org", "bn"))
