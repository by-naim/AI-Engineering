"""Private Telegram activity is driven by genuine, accepted learner actions."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules
from automation.telegram_delivery import split_text


class PrivateHeatmapTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "progress.sqlite3"
        self.today = date(2027, 1, 3)
        self.modules = load_modules()
        self.reopen()

    def reopen(self):
        self.engine = Engine(self.db, self.modules, today=lambda: self.today)
        self.bot = Bot(self.engine, self.modules, 42, "main")
        self.bot.preferences.set_language("en")

    def message(self, text, *, actor=42, chat=42, chat_type="private", is_bot=False):
        return self.bot.handle_update({
            "message": {
                "chat": {"id": chat, "type": chat_type},
                "from": {"id": actor, "is_bot": is_bot},
                "text": text,
            },
        })

    def current_count(self):
        return self.engine.activity_heatmap()["days"][self.today.isoformat()]

    def pass_assessment(self):
        self.message("/quiz")
        for q in self.bot.quiz:
            answer = "B" if q.objective else "I tested a realistic case"
            self.assertTrue(self.message("/answer " + answer))
        self.assertIn("Assessment recorded", self.message("/assessed yes"))

    def test_private_only_and_views_never_count(self):
        for cmd in ("/heatmap", "/heatmap log"):
            for kwargs in ({"actor": 43}, {"chat": 43}, {"chat_type": "group"}, {"is_bot": True}):
                self.assertIsNone(self.message(cmd, **kwargs))
        for cmd in ("/today", "/resources", "/quiz", "/hint", "/heatmap", "/progress", "/report", "/revision"):
            self.assertTrue(self.message(cmd))
        self.assertEqual(self.current_count(), 0)

    def test_accepted_activity_is_idempotent_and_preserves_progress(self):
        self.assertIn("valid topic", self.message("/heatmap log nope"))
        self.assertIn("Confirm both", self.message("/next"))
        self.assertIn("GitHub commit", self.message("/practiced https://example.com/fake"))
        self.assertEqual(self.current_count(), 0)
        self.assertIn("Study recorded privately", self.message("/heatmap log"))
        self.assertIn("already recorded", self.message("/heatmap log"))
        self.assertEqual(self.engine.current()["topic_id"], "foundations-001")
        self.assertFalse(self.engine.status()["practice_confirmed"])
        self.assertFalse(self.engine.status()["assessment_confirmed"])
        for _ in range(2):
            self.assertIn("Practice confirmed", self.message(
                "/practiced https://github.com/by-naim/sample/commit/1234567"
            ))
            self.pass_assessment()
        self.assertEqual(self.current_count(), 3)
        self.assertIn("Completed Python fundamentals", self.message("/next"))
        self.assertEqual(self.current_count(), 4)
        self.assertEqual(self.engine.activity_heatmap()["modules"]["foundations"]["completed"], 1)

        self.assertIn("not available", self.message("/revise foundations-001 pass"))
        self.today += timedelta(days=1)
        self.assertIn("Revision saved", self.message("/revise foundations-001 pass"))
        self.assertIn("not available", self.message("/revise foundations-001 retry"))
        self.assertEqual(self.current_count(), 1)
        self.reopen()
        heatmap = self.message("/heatmap")
        self.assertIn("Topics completed: 1/175", heatmap)
        self.assertIn("Days with recorded activity: 2", heatmap)
        self.assertNotIn("https://", heatmap)
        self.assertEqual(len(split_text(heatmap)), 1)
        self.assertEqual(self.current_count(), 1)

    def test_scored_assessment_attempt_counts_but_invalid_submissions_do_not(self):
        self.assertIn("Finish /quiz", self.message("/assessed yes"))
        self.message("/quiz")
        self.assertIn("No valid answer", self.message("/answer"))
        with self.assertRaisesRegex(ValueError, "Answer each objective"):
            self.engine.confirm_assessment([])
        self.assertEqual(self.current_count(), 0)

        for question in self.bot.quiz:
            self.message("/answer A" if question.objective else "/answer I tested a realistic case")
        self.assertIn("requires at least 80%", self.message("/assessed yes"))
        self.assertEqual(self.current_count(), 1)
        self.assertFalse(self.engine.status()["assessment_confirmed"])
        self.assertIn("requires at least 80%", self.message("/assessed yes"))
        self.assertEqual(self.current_count(), 1)

    def test_legacy_backfill_and_inclusive_window(self):
        first = (self.today - timedelta(days=364)).isoformat()
        prior = (self.today - timedelta(days=365)).isoformat()
        with sqlite3.connect(self.db) as db:
            db.execute("DROP TABLE learning_activity")
            db.execute(
                "INSERT INTO progress(topic_id,practice_date,assessment_date,completed_date) VALUES (?,?,?,?)",
                ("foundations-001", prior, first, first),
            )
            db.execute("INSERT INTO revision_log VALUES (?,?,?,?)", ("foundations-001", self.today.isoformat(), 0, None))
        self.reopen()
        days = self.engine.activity_heatmap()["days"]
        self.assertEqual(len(days), 365)
        self.assertEqual(next(iter(days)), first)
        self.assertEqual(next(reversed(days)), self.today.isoformat())
        self.assertEqual(days[first], 2)
        self.assertNotIn(prior, days)
        self.assertEqual(self.current_count(), 1)
        self.reopen()
        self.assertEqual(self.engine.activity_heatmap()["days"], days)

    def test_asia_dhaka_midnight_is_used_for_new_events(self):
        class FrozenDatetime(datetime):
            current = datetime(2027, 1, 2, 17, 59, tzinfo=timezone.utc)

            @classmethod
            def now(cls, tz=None):
                return cls.current.astimezone(tz)

        with patch("automation.engine.datetime", FrozenDatetime):
            engine = Engine(self.db, self.modules)
            bot = Bot(engine, self.modules, 42, "main")
            bot.preferences.set_language("en")
            self.assertIn("Study recorded", bot.command("/heatmap", "log"))
            FrozenDatetime.current += timedelta(minutes=1)
            self.assertIn("Study recorded", bot.command("/heatmap", "log"))
            days = engine.activity_heatmap()["days"]
            self.assertEqual((days["2027-01-02"], days["2027-01-03"]), (1, 1))
