"""Resource coverage and low-pressure prompt diversity."""
import unittest
from automation.coach_rubrics import ML, RELATED_ML
from automation.lessons import load_modules
from automation.telegram_delivery import evening_followup, format_lesson


class FollowupTests(unittest.TestCase):
    def test_every_ml_lesson_has_diverse_optional_video(self):
        for lesson in dict(load_modules())["machine-learning"]:
            with self.subTest(topic=lesson["topic_id"]):
                r = lesson["resources"]
                self.assertTrue(1 <= len(r["alternative_videos"]) <= 2)
                alternative = r["alternative_videos"][0]
                self.assertNotIn("StatQuest", alternative["creator"])
                self.assertNotEqual(alternative["creator"], r["primary_video"]["creator"])
                self.assertTrue(alternative["verified"])
                self.assertIn(alternative["url"], format_lesson(lesson, "standard", "https://example.org", "bn"))

    def test_full_ml_rubric_and_related_coverage(self):
        ids = {x["topic_id"].rsplit("-", 1)[1] for x in dict(load_modules())["machine-learning"]}
        self.assertEqual(set(ML), ids)
        self.assertEqual(set(RELATED_ML), ids)
        for key, rules in ML.items():
            self.assertTrue(rules)
            self.assertTrue(all(len(rule[2]) > 0 for rule in rules))
            self.assertTrue(set(RELATED_ML[key]) <= ids - {key})

    def test_legacy_evening_prompt_varies_by_weekday_and_language(self):
        lesson = dict(load_modules())["machine-learning"][7]
        for lang in ("bn", "en"):
            messages = [evening_followup(lesson, lang, i) for i in range(7)]
            self.assertEqual(len(set(messages)), 7)
            self.assertTrue(all(lesson["title"] in x for x in messages))
            if lang == "bn":
                self.assertTrue(all("সময় না হলে সমস্যা নেই" in x for x in messages))
