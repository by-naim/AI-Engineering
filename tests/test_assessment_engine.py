import unittest

from automation.assessment import Score, format_question, grade, hint, questions, score


class AssessmentEngineTests(unittest.TestCase):
    def setUp(self):
        self.lesson = {
            "assessment": {
                "concept": ["Explain the algorithm."],
                "interview": ["Describe one trade-off."],
                "coding": ["Implement the algorithm."],
                "debugging": [{"prompt": "Track down the bug.", "explanation": "Check the base case."}],
                "objective": [{
                    "prompt": "Which traversal visits a node before its children?",
                    "choices": ["In-order", "Pre-order", "Post-order"],
                    "answer": "B",
                    "explanation": "Pre-order visits the root first.",
                }],
            },
        }
        self.items = questions(self.lesson)
        self.mcq = self.items[-1]

    def test_existing_arrays_and_optional_categories(self):
        self.assertEqual(
            [question.category for question in self.items],
            ["concept", "interview", "coding", "debugging", "objective"],
        )
        self.assertFalse(self.items[0].objective)
        self.assertTrue(self.mcq.objective)
        self.assertEqual(len(questions({"assessment": {"concept": ["Hi?"]}})), 1)

    def test_display_and_hint_do_not_reveal_key_or_explanation(self):
        display = format_question(self.mcq)
        self.assertEqual(display.splitlines()[1:], ["A. In-order", "B. Pre-order", "C. Post-order"])
        self.assertNotIn("visits the root first", display)
        self.assertNotIn("Pre-order", hint(self.mcq))
        self.assertNotIn("visits the root first", repr(self.mcq))
        self.assertEqual(hint(self.mcq), hint(questions({"assessment": {"objective": [{
            "prompt": "What?", "choices": ["Red", "Blue"], "answer": "A",
        }]}})[0]))

    def test_only_valid_attempt_unlocks_feedback(self):
        for response in (None, "", " ", "Pre", "B because it visits first"):
            with self.subTest(response=response):
                result = grade(self.mcq, response)
                self.assertFalse(result.submitted)
                self.assertIsNone(result.explanation)
                self.assertIsNone(result.correct)
        wrong = grade(self.mcq, "A")
        self.assertTrue(wrong.submitted)
        self.assertFalse(wrong.correct)
        self.assertEqual(wrong.explanation, "Pre-order visits the root first.")

    def test_exact_normalized_letter_and_option(self):
        for response in (" b ", "Ｂ", "b)", " ＰＲＥ-order  "):
            with self.subTest(response=response):
                result = grade(self.mcq, response)
                self.assertTrue(result.correct)
                self.assertEqual(result.selected, "B")

    def test_free_responses_are_ungraded_and_feedback_is_gated(self):
        debug = self.items[3]
        self.assertIsNone(grade(debug, "").explanation)
        free = grade(debug, "I checked the recursion base case.")
        self.assertEqual(free.status, "self_assessment")
        self.assertEqual(free.explanation, "Check the base case.")
        self.assertIsNone(free.correct)

    def test_invalid_objective_data_fails_closed(self):
        for choices, answer in ((["One", "Two"], None), (["Same", "SAME"], "A"),
                                (["One", "Two"], "Z"), (["One"], "A")):
            with self.subTest(choices=choices, answer=answer):
                with self.assertRaises(ValueError):
                    questions({"assessment": {"objective": [
                        {"prompt": "Test?", "choices": choices, "answer": answer},
                    ]}})

    def test_aggregate_excludes_free_and_unsubmitted_responses(self):
        results = [grade(self.mcq, value) for value in ("A", "B", "", "unknown")]
        results.append(grade(self.items[0], "My reasoning."))
        self.assertEqual(score(results), Score(correct=1, total=2, ungraded=1, unsubmitted=2))
