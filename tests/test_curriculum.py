import unittest
from automation.curriculum import load_topics, next_topic

class CurriculumTests(unittest.TestCase):
    def test_starts_at_foundations(self):
        self.assertEqual(next_topic(set())["id"], "foundations-001")
    def test_advances_after_completion(self):
        self.assertEqual(next_topic({"foundations-001"})["id"], "foundations-002")
    def test_all_completed(self):
        self.assertIsNone(next_topic({t["id"] for t in load_topics()}))
    def test_unique_ids_and_titles(self):
        topics = load_topics()
        self.assertEqual(len(topics), len({t["id"] for t in topics}))
        self.assertEqual(len(topics), len({t["title"].casefold() for t in topics}))
    def test_missing_earlier_topic_not_skipped(self):
        self.assertEqual(next_topic({"foundations-002"})["id"], "foundations-001")
    def test_prerequisite_order(self):
        ids = [t["id"] for t in load_topics()]
        for before, after in [("machine-learning-007","machine-learning-003"), ("deep-learning-005","deep-learning-003"), ("computer-vision-014","computer-vision-010")]:
            self.assertLess(ids.index(before), ids.index(after))

if __name__ == "__main__":
    unittest.main()
