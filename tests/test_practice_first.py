"""Resource curation and practice-first presentation without learning-state changes."""
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from automation.bot import Bot
from automation.engine import Engine
from automation.lessons import generated_files, lesson_path, load_modules
from automation.notifications import Preferences
from automation.telegram_delivery import format_lesson, split_text


class PracticeFirstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = load_modules()
        cls.lessons = [lesson for _, lessons in cls.modules for lesson in lessons]
        cls.ml = dict(cls.modules)["machine-learning"]

    def test_resource_policy(self):
        self.assertEqual(len(self.lessons), 186)
        self.assertEqual(len(self.ml), 41)
        preferred = 0
        for lesson in self.lessons:
            with self.subTest(topic=lesson["topic_id"]):
                resources = lesson["resources"]
                primary = resources["primary_video"]
                self.assertNotIn("StatQuest", primary["creator"])
                self.assertLessEqual(len(resources["alternative_videos"]), 2)
                if lesson in self.ml and (
                    primary["creator"] == "CampusX" or primary["creator"].startswith("Krish Naik")
                ):
                    preferred += 1
        self.assertGreaterEqual(preferred, 30)

    def test_optional_exercises_have_verified_direct_links(self):
        exercises = 0
        for lesson in self.ml:
            for resource in lesson["resources"].get("practice_exercises", []):
                exercises += 1
                self.assertTrue(resource["verified"])
                self.assertTrue(resource["verification_scope"])
                self.assertRegex(resource["verification_date"], r"^\d{4}-\d{2}-\d{2}$")
                url = urlsplit(resource["url"])
                self.assertEqual(url.scheme, "https")
                self.assertEqual(url.netloc, "www.kaggle.com")
                self.assertRegex(url.path, r"^/code/[^/]+/exercise-[^/]+$")
        self.assertGreaterEqual(exercises, 10)

    def test_all_modes_show_practice_before_video_in_both_languages(self):
        lesson = next(lesson for lesson in self.ml if lesson["topic_id"] == "machine-learning-033")
        for lang, label in (("en", "Video optional"), ("bn", "ভিডিও দেখা ঐচ্ছিক")):
            for mode in ("quick", "standard", "deep"):
                with self.subTest(lang=lang, mode=mode):
                    result = format_lesson(lesson, mode, "https://example.org/lesson", lang)
                    self.assertIn(label, result)
                    self.assertLess(result.index(lesson["practice"]["tasks"][0]),
                                    result.index(lesson["resources"]["primary_video"]["url"]))
                    self.assertIn(lesson["resources"]["practice_exercises"][0]["url"], result)

    def test_all_lesson_messages_split_safely(self):
        for lesson in self.lessons:
            for lang in ("en", "bn"):
                for mode in ("quick", "standard", "deep"):
                    text = format_lesson(lesson, mode, "https://example.org/lesson", lang)
                    parts = split_text(text)
                    self.assertEqual("".join(parts), text)
                    self.assertTrue(all(0 < len(part.encode("utf-16-le")) <= 8192 for part in parts))

    def test_ml_page_places_practice_before_video(self):
        pages = generated_files()
        for lesson in self.ml:
            page = pages[lesson_path(lesson["topic_id"])]
            self.assertLess(page.index("## Practical implementation"), page.index("## Primary video"))
            self.assertIn("Optional exercises", page)

    def test_resource_and_practice_commands_are_read_only(self):
        with TemporaryDirectory() as tmp:
            db = Path(tmp) / "progress.sqlite3"
            engine = Engine(db, self.modules)
            prefs = Preferences(engine)
            prefs.set_mode("scheduled", "07:00")
            bot = Bot(engine, self.modules, 42, "main", preferences=prefs)
            bot.command("/goto", "machine-learning-033")
            def snapshot():
                with sqlite3.connect(db) as connection:
                    return list(connection.iterdump())
            before = snapshot()
            lesson = engine.current()
            for command in ("/today", "/practice", "/resources"):
                result = bot.command(command)
                self.assertIn(lesson["resources"]["practice_exercises"][0]["url"], result)
                self.assertEqual(snapshot(), before)
            self.assertIn("/practiced", bot.handle_update(
                {"message": {"chat": {"type": "private", "id": 42},
                             "from": {"id": 42}, "text": "/next"}}))
            self.assertFalse(engine.is_completed(lesson["topic_id"]))
            self.assertEqual(engine.current()["topic_id"], lesson["topic_id"])
            self.assertEqual(snapshot(), before)
