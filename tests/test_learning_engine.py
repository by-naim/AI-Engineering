from datetime import date, timedelta
import tempfile
import unittest
from pathlib import Path

from automation.engine import Engine, REVISION_INTERVALS


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "private.sqlite"
        self.today = date(2027, 1, 1)
        self.modules = [("demo", [
            {"topic_id": "one", "title": "One", "assessment": {"concept": ["why?"]}},
            {"topic_id": "two", "title": "Two", "assessment": {
                "concept": ["why?"], "objective": [
                    {"prompt": f"Prompt {i}", "choices": ["right", "wrong"], "answer": "A"}
                    for i in range(5)]
            }},
        ])]
        self.engine = Engine(self.path, self.modules, today=lambda: self.today)

    def test_order_gate_and_persistence(self):
        self.assertEqual(self.engine.current()["topic_id"], "one")
        self.assertEqual(self.engine.status()["completed"], 0)
        with self.assertRaises(ValueError):
            self.engine.complete()
        self.engine.confirm_practice()
        with self.assertRaises(ValueError):
            self.engine.complete()
        self.engine.set_mode("quick")
        self.engine.confirm_assessment()
        self.assertEqual(self.engine.complete()["topic_id"], "one")
        reloaded = Engine(self.path, self.modules, today=self.today)
        self.assertEqual(reloaded.current()["topic_id"], "two")
        self.assertEqual(reloaded.mode(), "quick")
        self.assertEqual(reloaded.report()["study_dates"], ["2027-01-01"])

    def test_objective_exact_pass_threshold_and_practice_url(self):
        self.engine.confirm_practice()
        self.engine.confirm_assessment()
        self.engine.complete()
        with self.assertRaises(ValueError):
            self.engine.confirm_assessment()
        with self.assertRaises(ValueError):
            self.engine.confirm_assessment(["A"] * 3 + ["B"] * 2)
        self.assertFalse(self.engine.status()["assessment_confirmed"])
        self.assertEqual(self.engine.confirm_assessment({2: "right", 3: "a", 4: "A", 5: "A", 6: "B"}), 0.8)
        with self.assertRaises(ValueError):
            self.engine.confirm_practice("https://github.com.attacker.test/a/b/commit/c0ffee0")
        url = "https://github.com/my-name/project/commit/c0ffee0"
        self.engine.confirm_practice(url)
        self.engine.complete()
        self.assertIsNone(self.engine.current())
        self.assertEqual(self.engine.report()["completed_lessons"][1]["practice_url"], url)
        self.assertEqual(self.engine.report()["completed_lessons"][1]["assessment_score"], 0.8)

    def test_weekly_weak_concepts_and_date_window(self):
        self.engine.confirm_practice()
        self.engine.confirm_assessment()
        self.engine.complete()
        with self.assertRaisesRegex(ValueError, "80%"):
            self.engine.confirm_assessment(["B"] * 5)
        report = self.engine.weekly()
        self.assertEqual(len(report["weak_concepts"]), 5)
        self.assertEqual(report["modules"]["demo"]["percent"], 50.0)
        self.assertEqual(len(report["completed"]), 1)
        self.engine.confirm_assessment(["A"] * 5)
        self.today += timedelta(days=7)
        self.assertEqual(self.engine.weekly()["completed"], [])
        self.assertEqual(self.engine.weekly()["weak_concepts"], [])
        self.assertEqual(self.engine.weekly()["current_topic"], "two")

    def test_pause_blocks_progress_and_keeps_lesson(self):
        self.engine.set_paused(True)
        self.assertTrue(self.engine.paused())
        self.assertEqual(self.engine.current()["topic_id"], "one")
        with self.assertRaises(ValueError):
            self.engine.confirm_practice()
        self.assertEqual(self.engine.report()["study_dates"], [])
        self.engine.set_paused(False)
        self.engine.confirm_practice()
        self.assertTrue(self.engine.status()["practice_confirmed"])

    def test_revision_reset_then_graduate(self):
        self.engine.confirm_practice()
        self.engine.confirm_assessment()
        self.engine.complete()
        self.assertEqual(self.engine.due(), [])
        with self.assertRaises(ValueError):
            self.engine.revision("one", True)
        self.today += timedelta(days=1)
        self.assertEqual(self.engine.due(), [
            {"topic_id": "one", "title": "One", "due_date": "2027-01-02", "stage": 0}])
        self.assertEqual(self.engine.revision("one", False), "2027-01-03")
        self.assertEqual(self.engine.due(), [])
        self.assertEqual(self.engine.status()["streak"], 2)
        for gap in REVISION_INTERVALS:
            self.today += timedelta(days=gap)
            last = self.engine.revision("one", True)
        self.assertIsNone(last)
        self.assertEqual(self.engine.due(), [])
        revisions = self.engine.report()["revisions"]
        self.assertEqual(len(revisions), 1 + len(REVISION_INTERVALS))
        self.assertFalse(revisions[0]["success"])
        self.assertTrue(revisions[-1]["success"])
