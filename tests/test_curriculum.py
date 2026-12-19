import unittest
from automation.curriculum import load_topics, next_topic

class CurriculumTests(unittest.TestCase):
    def test_starts_at_foundations(self):
        self.assertEqual(next_topic(set())["id"], "foundations-001")

    def test_advances_after_completion(self):
        self.assertEqual(next_topic({"foundations-001"})["id"], "foundations-002")

    def test_all_completed(self):
        self.assertIsNone(next_topic({t["id"] for t in load_topics()}))

if __name__ == "__main__":
    unittest.main()
