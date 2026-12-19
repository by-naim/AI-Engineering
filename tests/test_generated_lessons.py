import unittest

from automation.lessons import ROOT, generated_files, lesson_path, lesson_url, load_modules


class GeneratedLessonsTests(unittest.TestCase):
    def test_committed_output_is_deterministic_and_current(self):
        pages = generated_files()
        self.assertEqual(pages, generated_files())
        self.assertEqual(len(pages), 186)
        self.assertEqual(set(pages), {p.relative_to(ROOT).as_posix()
                                     for p in (ROOT / "docs/curriculum").rglob("*.md")})
        for path, body in pages.items():
            with self.subTest(path=path):
                self.assertEqual((ROOT / path).read_text(encoding="utf-8"), body)

    def test_learning_sections_and_reference(self):
        _, rows = load_modules()[0]
        lesson = rows[0]
        body = generated_files()[lesson_path(lesson["topic_id"])]
        for section in ("Learning objectives", "Prerequisites", "Primary video", "Official documentation",
                        "Practical implementation", "Acceptance criteria", "Conceptual questions"):
            self.assertIn(f"## {section}", body)
        self.assertIn(lesson["resources"]["primary_video"]["url"], body)
        self.assertIn("not evidence of learner completion", body)
        self.assertIn("/blob/feat/personal-learning-assistant/", lesson_url(lesson["topic_id"], "feat/personal-learning-assistant"))
