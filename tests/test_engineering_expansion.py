"""2027 additions: stable legacy coverage, app learning and progress safety."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.bot import Bot
from automation.coach_rubrics import coverage
from automation.engine import Engine, ENGINEERING_2027_ADDITIONS
from automation.github_coach import GitHubCoach, code_markers
from automation.lessons import generated_files, lesson_path, load_modules
from automation.notifications import Preferences


class EngineeringExpansionTests(TestCase):
    def setUp(self):
        self.modules = load_modules()
        self.lessons = {l["topic_id"]: l for _, rows in self.modules for l in rows}
        self.legacy = [(m, [l for l in rows if l["topic_id"] not in ENGINEERING_2027_ADDITIONS])
                       for m, rows in self.modules]
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "study.sqlite3"

    def test_old_ids_and_new_prerequisites(self):
        counts = {"foundations": 10, "machine-learning": 41, "deep-learning": 30,
                  "computer-vision": 25, "nlp": 10, "llm": 15, "rag": 12,
                  "modern-ai": 12, "applied-ai": 10, "career": 10}
        self.assertEqual(len(self.lessons), 186)
        self.assertEqual(len(ENGINEERING_2027_ADDITIONS), 11)
        self.assertEqual(set(self.lessons) - ENGINEERING_2027_ADDITIONS,
                         {f"{m}-{i:03d}" for m, count in counts.items() for i in range(1, count + 1)})
        order = list(self.lessons)
        pages = generated_files()
        for tid in ENGINEERING_2027_ADDITIONS:
            with self.subTest(topic=tid):
                lesson = self.lessons[tid]
                self.assertTrue(lesson["prerequisites"])
                self.assertTrue(lesson["related_topics"])
                for p in lesson["prerequisites"]:
                    self.assertIn(p, self.lessons)
                    self.assertLess(order.index(p), order.index(tid))
                for r in lesson["related_topics"]:
                    self.assertIn(r, self.lessons)
                    self.assertNotEqual(r, tid)
                self.assertTrue(lesson["practice"]["acceptance_criteria"])
                text = pages[lesson_path(tid)]
                self.assertLess(text.index("## Practical implementation"), text.index("## Primary video"))
                self.assertTrue(lesson["resources"]["primary_video"]["verified"])
                self.assertFalse(lesson["resources"]["primary_video"]["playback_verified"])

    def test_migration_preserves_previous_implicit_ml_topic_and_state(self):
        old = Engine(self.db, self.legacy)
        prefs = Preferences(old)
        prefs.set_mode("scheduled", "07:00")
        # Simulate the previous foundation topics having real completion records.
        with sqlite3.connect(self.db) as conn:
            conn.executemany("INSERT INTO progress(topic_id,completed_date) VALUES (?,?)",
                             [(l["topic_id"], "2026-12-22") for l in self.legacy[0][1]])
        prior = old.current()["topic_id"]
        self.assertEqual(prior, "machine-learning-001")
        old.confirm_practice()
        def records():
            with sqlite3.connect(self.db) as conn:
                return conn.execute("SELECT * FROM progress ORDER BY topic_id").fetchall()
        snapshot = records()
        new = Engine(self.db, self.modules)
        self.assertEqual(new.current()["topic_id"], prior)
        self.assertEqual(records(), snapshot)
        self.assertEqual(Preferences(new).get()["local_time"], "07:00")
        self.assertTrue(new.status()["practice_confirmed"])
        self.assertEqual(new.status()["completed"], 10)
        self.assertFalse(new.is_completed("foundations-014"))
        self.assertEqual(Engine(self.db, self.modules).current()["topic_id"], prior)
        new.goto_topic("foundations-014")
        self.assertEqual(Engine(self.db, self.modules).current()["topic_id"], "foundations-014")

    def test_explicit_selection_survives_and_fresh_database_uses_new_order(self):
        old = Engine(self.db, self.legacy)
        old.goto_topic("machine-learning-008")
        updated = Engine(self.db, self.modules)
        self.assertEqual(updated.current()["topic_id"], "machine-learning-008")
        fresh_db = Path(self.temp.name) / "fresh.db"
        fresh = Engine(fresh_db, self.modules)
        with sqlite3.connect(fresh_db) as conn:
            conn.executemany("INSERT INTO progress(topic_id,completed_date) VALUES (?,?)",
                             [(l["topic_id"], "2026-12-22") for l in self.legacy[0][1]])
        self.assertEqual(fresh.current()["topic_id"], "foundations-011")
        self.assertEqual(Engine(fresh_db, self.modules).current()["topic_id"], "foundations-011")

    def test_new_topic_navigation_and_static_evidence_are_not_completion(self):
        engine = Engine(self.db, self.modules)
        coach = GitHubCoach(engine, self.modules)
        bot = Bot(engine, self.modules, 42, "main", coach=coach)
        self.assertIn("foundations-014", bot.command("/search", "FastAPI"))
        bot.command("/goto", "foundations-014")
        self.assertEqual(engine.current()["topic_id"], "foundations-014")
        path = "practice/foundations/foundations-014/app.py"
        self.assertEqual(coach.topic_for_path(path), "foundations-014")
        self.assertIsNone(coach.topic_for_path("practice/applied-ai/applied-ai-011/Dockerfile"))
        marks, status = code_markers(path, """from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()
class Request(BaseModel):
    x: int
@app.get('/health')
def health(): return {'ok': True}
@app.post('/predict')
def predict(req: Request): return {'y': req.x * 2 + 1}
""")
        self.assertEqual(status, "parsed")
        checks = coverage("foundations-014", marks)
        self.assertEqual([row[2] for row in checks], [True, True, False])
        self.assertIn("applied-ai-011", [l["topic_id"] for l in coach.related("foundations-014")])
        self.assertIn("FastAPI", bot.command("/checklist", "foundations-014"))
        self.assertIn("/practiced", bot.handle_update({"message": {"chat": {"id": 42, "type": "private"}, "from": {"id": 42}, "text": "/next"}}))
        self.assertFalse(engine.is_completed("foundations-014"))
        self.assertEqual(engine.status()["completed"], 0)
