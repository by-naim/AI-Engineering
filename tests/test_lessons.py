import json
import unittest
from pathlib import Path
from urllib.parse import urlparse
from automation.curriculum import load_topics

class LessonTests(unittest.TestCase):
    def test_foundation_drafts(self):
        root = Path(__file__).resolve().parents[1]
        topics = {t["id"]: t for t in load_topics()}
        paths = list((root / "curriculum" / "lessons").glob("*.json"))
        self.assertEqual(len([p for p in paths if p.stem.startswith("foundations-")]), 10)
        for path in paths:
            with self.subTest(path=path.name):
                d = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(d["topic_id"], path.stem)
                self.assertEqual(d["title"], topics[path.stem]["title"])
                self.assertTrue(d["objectives"])
                self.assertTrue(d["practice"]["tasks"])
                for key in ("concept", "interview", "coding"):
                    self.assertTrue(d["assessment"][key])
                r = d["resources"]
                self.assertLessEqual(len(r["alternative_videos"]), 2)
                for link in r["readings"] + r["alternative_videos"] + ([r["primary_video"]] if r["primary_video"] else []):
                    self.assertEqual(urlparse(link["url"]).scheme, "https")
                    self.assertTrue(urlparse(link["url"]).netloc)
                if d["status"] == "ready":
                    self.assertTrue(r["primary_video"]["verified"])
                    self.assertTrue(all(x["verified"] for x in r["readings"]))
