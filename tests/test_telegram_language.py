import json
import unittest
from pathlib import Path

from automation.telegram_delivery import evening_followup, format_lesson


class TelegramLanguageTests(unittest.TestCase):
    def test_bengali_labels_preserve_technical_content(self):
        path = Path(__file__).resolve().parents[1] / "curriculum/lessons/deep-learning-030.json"
        lesson = json.loads(path.read_text(encoding="utf-8"))
        url = "https://github.com/by-naim/AI-Engineering"
        result = format_lesson(lesson, "quick", url, lang="bn")
        primary = lesson["resources"]["primary_video"]
        for content in (lesson["title"], url, primary["title"], primary["url"],
                        *lesson["practice"]["tasks"], *lesson["assessment"]["interview"],
                        "ভিডিও দেখা ঐচ্ছিক", "মূল ভিডিও", "হাতে-কলমে অনুশীলন"):
            self.assertIn(content, result)
        self.assertIn("সময় না হলে সমস্যা নেই", evening_followup(lesson, "bn"))
        self.assertIn(lesson["title"], evening_followup(lesson, "bn"))
        self.assertEqual(format_lesson(lesson, "quick", url),
                         format_lesson(lesson, "quick", url, lang="en"))
