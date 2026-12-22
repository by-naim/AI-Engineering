"""Navigation through actual Telegram update payloads using the real curriculum."""
from datetime import date, datetime, timedelta
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.assistant import automatic_delivery, handle_updates
from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences
from automation.telegram_commands import command_list
from automation.telegram_delivery import split_text


class NavigationTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "study.sqlite3"
        self.modules = load_modules()
        self.day = date(2026, 12, 22)
        self.open()

    def open(self):
        self.engine = Engine(self.db, self.modules, today=lambda: self.day)
        self.prefs = Preferences(self.engine)
        self.bot = Bot(self.engine, self.modules, 42, "main", preferences=self.prefs)

    @staticmethod
    def payload(text, actor=42, chat=42, chat_type="private", bot=False, update_id=1):
        return {"update_id": update_id, "message": {"chat": {"id": chat, "type": chat_type},
                "from": {"id": actor, "is_bot": bot}, "text": text}}

    def send(self, text, **kwargs):
        return self.bot.handle_update(self.payload(text, **kwargs))

    def active(self):
        lesson = self.engine.current()
        return lesson["topic_id"] if lesson else None

    def snapshot(self):
        # Deliberately exclude navigation selection and the language preference.
        tables = ("progress", "quiz_sessions", "revision_log", "weak_concepts", "study_dates",
                  "learning_activity", "notification_preferences", "settings")
        with sqlite3.connect(self.db) as conn:
            return {table: conn.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall() for table in tables}

    def finish(self, tid):
        self.send(f"/goto {tid}")
        self.send("/quiz")
        for q in self.bot.quiz:
            self.send("/answer " + (q._answer if q.objective else "I tested the solution."))
        self.send("/practiced")
        self.send("/assessed yes")
        self.send("/next")
        self.assertTrue(self.engine.is_completed(tid))

    def test_modules_aliases_and_all_lesson_ids(self):
        self.assertEqual(self.prefs.language(), "bn")
        response = self.send("/topics")
        for module, _ in self.modules:
            self.assertIn(module.replace("-", " ").title(), response)
        self.assertIn("/topics ml", response)
        for alias in ("ml", "machine-learning", "Machine Learning"):
            response = self.send("/topics " + alias)
            for lesson in dict(self.modules)["machine-learning"]:
                self.assertIn(lesson["topic_id"], response)
            self.assertIn("সম্পন্ন হয়নি", response)
            self.assertNotIn("foundations-001", response)
        self.assertEqual(len(self.engine.topic_catalog()), 175)
        self.assertRegex(self.send("/topics invalid"), "মডিউল")
        self.assertEqual(self.active(), "foundations-001")

    def test_search_is_case_insensitive_read_only(self):
        state = self.snapshot()
        response = self.send("/search Linear REGRESSION")
        self.assertIn("machine-learning-008", response)
        self.assertIn("Linear regression", response)
        self.assertIn("machine-learning-008", self.send("/search machine-learning-008"))
        self.assertIn("কোনো টপিক", self.send("/search definitely-no-such-topic"))
        self.assertIn("/search KEYWORD", self.send("/search"))
        self.assertEqual(self.snapshot(), state)
        self.assertEqual(self.active(), "foundations-001")

    def test_goto_and_back_keep_quiz_and_no_false_progress(self):
        self.prefs.set_mode("scheduled", "07:00")
        self.prefs.revision_hints(True)
        self.engine.confirm_practice()
        self.send("/quiz")
        self.send("/answer B" if self.bot.quiz[0].objective else "/answer practice")
        original = self.engine.current()
        state = self.snapshot()
        self.send("/goto machine-learning-008")
        self.assertEqual(self.active(), "machine-learning-008")
        self.assertIn("Linear regression", self.send("/today"))
        self.assertEqual(self.snapshot(), state)
        self.send("/goto deep-learning-001")
        self.open()
        self.assertEqual(self.active(), "deep-learning-001")
        self.assertIn("machine-learning-008", self.send("/back"))
        self.assertIn("foundations-001", self.send("/back"))
        self.assertIn("আগের টপিক নেই", self.send("/back"))
        self.assertEqual(self.prefs.load_quiz(original)[0], 1)
        self.assertIn("প্রশ্ন 2/", self.send("/quiz"))
        self.assertEqual(self.snapshot(), state)
        self.assertEqual(self.engine.status()["completed"], 0)

    def test_direct_path_advances_after_mastery_not_to_foundations(self):
        self.send("/goto machine-learning-008")
        self.assertIn("/practiced", self.send("/next"))
        self.assertEqual(self.active(), "machine-learning-008")
        self.finish("machine-learning-008")
        self.assertEqual(self.active(), "machine-learning-009")
        self.assertEqual(self.engine.status()["completed"], 1)
        self.assertFalse(self.engine.is_completed("foundations-001"))
        self.assertFalse(self.engine.is_completed("machine-learning-001"))
        self.assertIn("সম্পন্ন", self.send("/topics ml"))

    def test_completed_review_keeps_record_and_revision_history(self):
        self.finish("foundations-001")
        self.day += timedelta(days=1)
        self.send("/revise foundations-001 pass")
        state = self.snapshot()
        self.send("/goto machine-learning-008")
        self.send("/goto foundations-001")
        self.assertEqual(self.active(), "foundations-001")
        self.assertIn("সম্পন্ন টপিকের রিভিশন", self.send("/today"))
        for command in ("/practiced", "/next", "/done", "/defer"):
            self.assertIn("আগেই সম্পন্ন", self.send(command))
        self.assertEqual(self.snapshot(), state)
        self.open()
        self.assertIn("machine-learning-008", self.send("/back"))
        self.assertEqual(self.snapshot(), state)

    def test_invalid_and_unauthorized_commands_do_not_change_state(self):
        state = self.snapshot()
        for kwargs in ({"actor": 43}, {"chat": 43}, {"chat_type": "group"}, {"bot": True}):
            for text in ("/goto machine-learning-008", "/topics ml", "/search linear", "/back", "/language en"):
                self.assertIsNone(self.send(text, **kwargs))
        for command in ("/goto", "/goto invalid", "/goto ../../etc/passwd", "/back extra"):
            self.assertTrue(self.send(command))
        self.assertEqual(self.active(), "foundations-001")
        self.assertEqual(self.prefs.language(), "bn")
        self.assertEqual(self.snapshot(), state)

    def test_existing_db_migration_preserves_state(self):
        self.engine.confirm_practice()
        self.prefs.set_mode("scheduled", "07:00")
        self.prefs.save_quiz(self.engine.current(), 1, {"1": "B"})
        state = self.snapshot()
        with sqlite3.connect(self.db) as conn:
            for table in ("navigation_history", "navigation_state", "interface_preferences"):
                conn.execute(f"DROP TABLE {table}")
        self.open()
        self.assertEqual(self.prefs.language(), "bn")
        self.assertEqual(self.snapshot(), state)
        self.assertEqual(self.active(), "foundations-001")
        self.send("/language en")
        self.open()
        self.assertEqual(self.prefs.language(), "en")
        self.assertNotRegex(self.send("/help"), r"[\u0980-\u09ff]")
        self.assertEqual(self.snapshot(), state)

    def test_actual_update_dispatch_and_duplicate_watermark(self):
        class Client:
            def __init__(self): self.messages = []
            def send(self, chat, part): self.messages.append((chat, part)); return len(self.messages)
        client = Client()
        commands = ["/topics", "/topics ml", "/search linear regression", "/goto machine-learning-008",
                    "/today", "/goto deep-learning-001", "/back", "/language en", "/help"]
        updates = [self.payload(text, update_id=i+1) for i, text in enumerate(commands)]
        handle_updates(client, 42, self.bot, self.db, updates)
        before = len(client.messages)
        handle_updates(client, 42, self.bot, self.db, updates)
        self.assertEqual(len(client.messages), before)
        self.assertTrue(all(chat == 42 for chat, _ in client.messages))
        self.assertTrue(all(len(part.encode("utf-16-le")) // 2 <= 4096 for _, part in client.messages))
        self.assertEqual(self.active(), "machine-learning-008")
        self.assertEqual(self.prefs.language(), "en")
        for command in ("topics", "search", "goto", "back", "language", "heatmap"):
            self.assertIn(command, {row["command"] for row in command_list()})
        self.assertEqual(self.engine.status()["completed"], 0)
        self.prefs.set_mode("scheduled", "07:00")
        now = datetime(2026, 12, 22, 7, 1, tzinfo=DHAKA)
        self.assertEqual(automatic_delivery(client, 42, self.engine, self.prefs, self.db, "main", now=now)["status"], "delivered")
        self.assertIn("Linear regression", "\n".join(part for _, part in client.messages[before:]))
        self.assertEqual(self.engine.status()["completed"], 0)
