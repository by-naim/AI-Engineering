import json
from pathlib import Path
import sqlite3
import tempfile
from threading import Event, Thread
import unittest

from automation.telegram_delivery import (
    AmbiguousDelivery, Rejected, Telegram, deliver, format_lesson, split_text,
)


class TelegramTests(unittest.TestCase):
    def test_rate_limit_then_success(self):
        calls, waits = [], []
        responses = iter([(429, {"parameters": {"retry_after": 2}}),
                          (200, {"ok": True, "result": {"message_id": 4}})])
        def transport(url, body, timeout):
            calls.append((url.rsplit("/", 1)[-1], body["text"], timeout))
            return next(responses)
        bot = Telegram("123:secret", transport, waits.append)
        self.assertEqual(bot.send(-15, "হ্যালো"), 4)
        self.assertEqual(calls, [("sendMessage", "হ্যালো", 15)] * 2)
        self.assertEqual(waits, [2])

    def test_unreasonable_rate_limit_does_not_sleep(self):
        bot = Telegram("123:secret", lambda *_: (429, {"parameters": {"retry_after": 99}}),
                       lambda _: self.fail("Unexpected sleep"))
        with self.assertRaises(Rejected):
            bot.send(-15, "hello")

    def test_transport_failure_is_not_retried_and_does_not_expose_token(self):
        calls = []
        def transport(url, *_):
            calls.append(None)
            raise OSError(url)
        with self.assertRaises(AmbiguousDelivery) as error:
            Telegram("123:secret", transport).send("42", "test")
        self.assertNotIn("secret", str(error.exception))
        self.assertTrue(error.exception.__suppress_context__)
        self.assertEqual(len(calls), 1)

    def test_updates(self):
        def transport(url, payload, timeout):
            self.assertEqual((url.rsplit("/", 1)[-1], payload, timeout),
                             ("getUpdates", {"offset": 43, "timeout": 20}, 25))
            return 200, {"ok": True, "result": [{"update_id": 44}]}
        self.assertEqual(Telegram("123:secret", transport).updates(43, 20), [{"update_id": 44}])

    def test_utf16_split_preserves_original(self):
        text = ("বাংলা 🦉\n" * 900) + "😀" * 1219
        parts = split_text(text)
        self.assertGreater(len(parts), 1)
        self.assertEqual("".join(parts), text)
        self.assertTrue(all(0 < len(p.encode("utf-16-le")) <= 8192 for p in parts))

    def test_formats_real_lesson_including_video_chapters(self):
        path = Path(__file__).resolve().parents[1] / "curriculum/lessons/deep-learning-030.json"
        lesson = json.loads(path.read_text())
        formatted = format_lesson(lesson, "quick", "https://github.com/lesson")
        for string in ("Objectives", "Primary video", "Readings", "Practice data",
                       "Practical tasks", "Concept questions", "Interview practice",
                       "Coding challenge", "https://github.com/lesson"):
            self.assertIn(string, formatted)
        for chapter in lesson["resources"]["primary_video"]["sections"]:
            self.assertIn(chapter, formatted)


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "state.db"

    def run_delivery(self, client, text="m" * 4100):
        return deliver(client, "-100", self.db, "2026-12-19", ["topic"], text)

    def test_confirmed_parts_survive_reopen_and_content_conflicts(self):
        calls = []
        class Client:
            def send(self, chat, part):
                calls.append((chat, part))
                return len(calls)
        client = Client()
        result = self.run_delivery(client)
        self.assertEqual(result, {"status": "delivered", "message_ids": [1, 2], "parts": 2})
        self.assertEqual(self.run_delivery(client), result)
        self.assertEqual(self.run_delivery(client, "changed")["status"], "conflict")
        self.assertEqual(len(calls), 2)

    def test_explicit_rejection_only_retries_unsent_part(self):
        calls = []
        class Client:
            def send(self, chat, part):
                calls.append(part)
                if len(calls) == 2:
                    raise Rejected("rejected")
                return len(calls)
        client = Client()
        self.assertEqual(self.run_delivery(client)["status"], "rejected")
        self.assertEqual(self.run_delivery(client)["message_ids"], [1, 3])
        self.assertEqual(list(map(len, calls)), [4096, 4, 4])

    def test_ambiguous_part_is_never_resent_or_skipped(self):
        calls = []
        class Client:
            def send(self, chat, part):
                calls.append(part)
                raise AmbiguousDelivery("unknown")
        client = Client()
        result = self.run_delivery(client)
        self.assertEqual(result["status"], "uncertain")
        self.assertEqual(self.run_delivery(client), result)
        self.assertEqual(len(calls), 1)
        with sqlite3.connect(self.db) as conn:
            self.assertEqual(conn.execute("SELECT state FROM telegram_part").fetchall(), [("reserved",)])

    def test_overlapping_runs_have_one_sender(self):
        started, release = Event(), Event()
        outcomes = []
        class First:
            def send(self, chat, part):
                started.set()
                if not release.wait(5):
                    raise AssertionError("Competing run did not finish")
                return 8
        worker = Thread(target=lambda: outcomes.append(self.run_delivery(First(), "one part")))
        worker.start()
        try:
            self.assertTrue(started.wait(5))
            self.assertEqual(self.run_delivery(object(), "one part")["status"], "uncertain")
        finally:
            release.set()
            worker.join(5)
        self.assertEqual(outcomes[0]["message_ids"], [8])

    def test_unexpected_interruption_leaves_committed_reservation(self):
        class Interrupt:
            def send(self, chat, part):
                raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.run_delivery(Interrupt())
        self.assertEqual(self.run_delivery(object())["status"], "uncertain")
