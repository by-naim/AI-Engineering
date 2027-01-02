"""Regression tests for ordinary Telegram replies and gated topic navigation."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.assistant import handle_updates
from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import load_modules
from automation.notifications import Preferences


class QuizConversationTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "learning.sqlite3"
        self.modules = load_modules()
        self.open()

    def open(self):
        self.engine = Engine(self.db, self.modules)
        self.prefs = Preferences(self.engine)
        self.bot = Bot(self.engine, self.modules, 42, "main", preferences=self.prefs)

    @staticmethod
    def update(text, *, sender=42, chat=42, kind="private", is_bot=False, update_id=1):
        return {"update_id": update_id, "message": {
            "chat": {"id": chat, "type": kind},
            "from": {"id": sender, "is_bot": is_bot},
            "text": text}}

    def send(self, text, **kwargs):
        return self.bot.handle_update(self.update(text, **kwargs))

    def checkpoint(self):
        return self.prefs.load_quiz(self.engine.current())

    def test_linear_regression_plain_bengali_text_advances_and_completion_is_explicit(self):
        self.send("/goto machine-learning-008")
        first = self.send("/quiz")
        self.assertIn("প্রশ্ন 1/", first)
        self.assertIn("সরাসরি উত্তর", first)
        self.assertIn("least squares", first)
        answer = "রৈখিক সম্পর্ক ও ত্রুটির স্বাধীনতা বিবেচনা করি।"
        second = self.send(answer)
        self.assertIn("প্রশ্ন 2/", second)
        self.assertEqual(self.checkpoint(), (1, {}))
        self.assertNotIn(answer, self.db.read_bytes().decode("utf-8", errors="ignore"))
        total = len(self.bot.quiz)
        for _ in range(total - 1):
            response = self.send("নিজে কোড চালিয়ে ফল পরীক্ষা করেছি।")
        self.assertIn("/assessed yes", response)
        self.assertIn("/practiced", response)
        self.assertEqual(self.checkpoint(), (total, {}))
        self.assertFalse(self.engine.status()["assessment_confirmed"])
        self.assertEqual(self.engine.status()["completed"], 0)
        self.assertIn("যাচাই সেভ হয়েছে", self.send("/assessed yes"))
        blocked = self.send("/next")
        self.assertIn("/practiced", blocked)
        self.assertIn("কুইজ ও যাচাই: নিশ্চিত হয়েছে", blocked)
        self.assertFalse(self.engine.is_completed("machine-learning-008"))
        self.send("/practiced")
        self.assertIn("Gradient descent", self.send("/next"))
        self.assertTrue(self.engine.is_completed("machine-learning-008"))
        self.assertEqual(self.engine.current()["topic_id"], "machine-learning-009")

    def test_plain_mcq_invalid_then_valid_and_objective_gate_preserved(self):
        self.send("/language en")
        self.send("/quiz")
        # Foundations contains free responses followed by scored MCQs.
        while not self.bot.quiz[self.bot.quiz_index].objective:
            self.send("My own explanation.")
        index = self.bot.quiz_index
        q = self.bot.quiz[index]
        invalid = self.send("Z")
        self.assertIn("No valid answer recorded", invalid)
        self.assertIn(f"Question {index + 1}/", invalid)
        self.assertEqual(self.checkpoint()[0], index)
        wrong = next(letter for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(q.choices)] if letter != q._answer)
        self.assertIn("Incorrect.", self.send(wrong))
        self.assertEqual(self.checkpoint()[0], index + 1)
        # Submit incorrect choices for all objective questions, then verify the
        # existing 80% requirement still rejects a knowingly wrong attempt.
        while self.bot.quiz_index < len(self.bot.quiz):
            q = self.bot.quiz[self.bot.quiz_index]
            self.send(next(letter for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(q.choices)] if letter != q._answer)
                      if q.objective else "My own explanation.")
        self.assertIn("at least 80%", self.send("/assessed yes"))
        self.send("/practiced")
        self.assertIn("/quiz reset", self.send("/next"))
        self.assertFalse(self.engine.is_completed("foundations-001"))
        self.assertIn("Question 1/", self.send("/quiz reset"))
        while self.bot.quiz_index < len(self.bot.quiz):
            q = self.bot.quiz[self.bot.quiz_index]
            response = self.send(q._answer if q.objective else "My own explanation.")
            if q.objective:
                self.assertIn("Correct.", response)
        self.assertIn("Assessment recorded", self.send("/assessed yes"))
        self.assertIn("Completed Python fundamentals", self.send("/next"))

    def test_multiline_explicit_answer_and_hint_do_not_skip_question(self):
        self.send("/goto machine-learning-008")
        self.send("/quiz")
        self.assertIn("প্রশ্ন 1/", self.send("/hint"))
        self.assertEqual(self.checkpoint()[0], 0)
        self.assertIn("প্রশ্ন 1/", self.send("/answer"))
        self.assertIn("প্রশ্ন 1/", self.send("next"))
        self.assertIn("প্রশ্ন 1/", self.send("skip"))
        self.assertEqual(self.checkpoint()[0], 0)
        self.assertIn("প্রশ্ন 2/", self.send("  /answer\nMy first line.\nMy second line.  "))
        self.assertEqual(self.checkpoint()[0], 1)

    def test_old_attempt_and_restart_recovery_keep_index(self):
        self.send("/goto machine-learning-008")
        # A previously saved checkpoint has no process-local reply context.
        self.prefs.save_quiz(self.engine.current(), 1, {})
        self.open()
        self.assertIn("সেভ হয়নি", self.send("এই উত্তরটি এখনো সেভ হবে না"))
        self.assertEqual(self.checkpoint()[0], 1)
        self.assertIn("প্রশ্ন 2/", self.send("/quiz"))
        self.assertIn("প্রশ্ন 3/", self.send("প্রশ্নের দ্বিতীয় উত্তর"))
        self.assertEqual(self.checkpoint()[0], 2)
        self.open()
        self.assertIn("প্রশ্ন 3/", self.send("/quiz"))
        self.assertIn("/assessed yes", self.send("/answer\nশেষ উত্তর"))
        self.assertEqual(self.checkpoint()[0], 3)

    def test_quiz_pause_other_commands_navigation_and_auth_prevent_accidental_answers(self):
        self.assertIsNone(self.send("Hello before opening quiz"))
        self.send("/goto machine-learning-008")
        self.send("/quiz")
        for kwargs in ({"sender": 7}, {"chat": 9}, {"kind": "group"}, {"is_bot": True}):
            self.assertIsNone(self.send("untrusted answer", **kwargs))
        self.assertEqual(self.checkpoint()[0], 0)
        self.send("/quiz pause")
        self.assertIn("সেভ হয়নি", self.send("Unrelated message"))
        self.assertEqual(self.checkpoint()[0], 0)
        self.send("/quiz")
        self.send("/today")
        self.assertIn("সেভ হয়নি", self.send("Unrelated message"))
        self.assertEqual(self.checkpoint()[0], 0)
        self.assertIn("প্রশ্ন 2/", self.send("/answer A real explanation"))
        self.send("/goto machine-learning-009")
        self.assertIsNone(self.send("Unrelated to new topic"))
        self.send("/back")
        self.assertIn("প্রশ্ন 2/", self.send("/quiz"))
        self.assertEqual(self.checkpoint()[0], 1)
        self.assertEqual(self.engine.status()["completed"], 0)

    def test_next_explains_exact_remaining_checks_and_keeps_topic(self):
        self.send("/goto machine-learning-008")
        first = self.send("/next")
        self.assertIn("/quiz", first)
        self.assertIn("/practiced", first)
        self.send("/practiced")
        self.send("/quiz")
        blocked = self.send("/next")
        self.assertIn("অনুশীলন: নিশ্চিত হয়েছে", blocked)
        self.assertIn("কুইজ: 0/3", blocked)
        self.assertIn("প্রশ্ন 1/3", blocked)
        self.assertIn("/defer", blocked)
        self.assertIn("প্রশ্ন 2/3", self.send("প্রথম উত্তরের ব্যাখ্যা"))
        self.assertEqual(self.engine.current()["topic_id"], "machine-learning-008")
        self.assertEqual(self.engine.status()["completed"], 0)

    def test_polling_update_batch_delivers_next_question_once_for_plain_reply(self):
        class Client:
            def __init__(self):
                self.messages = []
            def send(self, chat, text):
                self.messages.append(text)
                return len(self.messages)
        self.send("/goto machine-learning-008")
        client = Client()
        updates = [self.update("/quiz", update_id=700), self.update("নিজের উত্তর", update_id=701)]
        handle_updates(client, 42, self.bot, self.db, updates)
        self.assertEqual(len(client.messages), 2)
        self.assertIn("প্রশ্ন 1/3", client.messages[0])
        self.assertIn("প্রশ্ন 2/3", client.messages[1])
        handle_updates(client, 42, self.bot, self.db, updates)
        self.assertEqual(len(client.messages), 2)
        self.assertEqual(self.checkpoint()[0], 1)
