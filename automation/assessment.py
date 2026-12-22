"""Offline assessment helpers for lesson JSON.

Only multiple-choice questions with authored keys are automatically graded.
The display and hint helpers never disclose that metadata. This is a practice
interface, not an exam security boundary: the original files contain the keys.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from string import ascii_uppercase
import re
import unicodedata


CATEGORIES = ("concept", "interview", "coding", "debugging", "objective")
_HINTS = {
    "concept": "Try a concrete example and a counterexample before generalizing.",
    "interview": "State your assumption, compare alternatives, and explain the trade-off.",
    "coding": "Start with the smallest input and write one edge-case test before implementing.",
    "debugging": "Reproduce the symptoms and isolate one possible cause at a time.",
    "objective": "Try to explain the result to yourself before comparing the choices.",
}

_HINTS_BN = {
    "concept": "সাধারণ নিয়ম বলার আগে একটি উদাহরণ আর একটি বিপরীত উদাহরণ ভেবে দেখো।",
    "interview": "তোমার অনুমানটা বলো, বিকল্পগুলো তুলনা করো, আর কোনটার কী সুবিধা-অসুবিধা আছে বোঝাও।",
    "coding": "সবচেয়ে ছোট input দিয়ে শুরু করো। Implementation-এর আগে একটি edge-case test লেখো।",
    "debugging": "আগে সমস্যাটা আবার ঘটিয়ে দেখো। তারপর একবারে একটি সম্ভাব্য কারণ পরীক্ষা করো।",
    "objective": "অপশনগুলো মেলানোর আগে উত্তরটা কেন এমন হবে, নিজে বুঝিয়ে দেখো।",
}


@dataclass(frozen=True)
class Question:
    category: str
    prompt: str
    choices: tuple[str, ...] = ()
    _answer: str | None = field(default=None, repr=False)
    _explanation: str | None = field(default=None, repr=False)

    _explanation_bn: str | None = field(default=None, repr=False)

    @property
    def objective(self):
        return bool(self.choices)


@dataclass(frozen=True)
class Grade:
    submitted: bool
    status: str
    correct: bool | None = None
    explanation: str | None = None
    selected: str | None = None
    explanation_bn: str | None = None


@dataclass(frozen=True)
class Score:
    correct: int
    total: int
    ungraded: int
    unsubmitted: int


def _normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _choice_label(choices, response):
    """Resolve case-insensitive choice letters or whole option text, not substrings."""
    if not isinstance(response, str):
        return None
    normalized = _normalized(response)
    match = re.fullmatch(r"([a-z])(?:[.)])?", normalized)
    text_matches = [
        ascii_uppercase[i] for i, option in enumerate(choices)
        if normalized == _normalized(option)
    ]
    if match:
        label = match[1].upper()
        if label in ascii_uppercase[:len(choices)]:
            # A bare letter always refers to the printed choice label.
            return label
    return text_matches[0] if len(text_matches) == 1 else None


def questions(lesson):
    """Parse assessment arrays in the public category order.

    Free-response items may be strings or objects with a prompt and optional
    explanation and optional authored explanation_bn. Each objective object requires prompt, choices and answer;
    use an A–Z choice label or the exact text of a choice as its answer.
    """
    assessment = lesson.get("assessment", {})
    if not isinstance(assessment, Mapping):
        raise ValueError("assessment must be a mapping of category names to arrays")
    output = []
    for category in CATEGORIES:
        entries = assessment.get(category, [])
        if not isinstance(entries, (list, tuple)):
            raise ValueError(f"{category} must be an array")
        for entry in entries:
            if isinstance(entry, str):
                entry = {"prompt": entry}
            if not isinstance(entry, Mapping):
                raise ValueError(f"{category} question must be text or an object")
            prompt = entry.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError(f"{category} question requires a prompt")
            explanation = entry.get("explanation")
            if explanation is not None and not isinstance(explanation, str):
                raise ValueError(f"{category} explanation must be text")
            explanation_bn = entry.get("explanation_bn")
            if explanation_bn is not None:
                if not isinstance(explanation_bn, str) or not explanation_bn.strip():
                    raise ValueError(f"{category} Bengali explanation must be nonempty text")
                explanation_bn = explanation_bn.strip()
            if category == "objective":
                choices = entry.get("choices")
                if (not isinstance(choices, (list, tuple)) or not 2 <= len(choices) <= 26
                        or any(not isinstance(choice, str) or not choice.strip()
                               for choice in choices)):
                    raise ValueError("objective question requires 2 to 26 text choices")
                if len({_normalized(choice) for choice in choices}) != len(choices):
                    raise ValueError("objective choices must be unique")
                answer = _choice_label(choices, entry.get("answer"))
                if answer is None:
                    raise ValueError("objective question requires an explicit valid answer")
                question = Question(category, prompt.strip(), tuple(choices), answer, explanation, explanation_bn)
            else:
                question = Question(category, prompt.strip(), _explanation=explanation,
                                    _explanation_bn=explanation_bn)
            output.append(question)
    return tuple(output)


def format_question(question):
    """Format the prompt and, for multiple choice, its options but not its key."""
    lines = [question.prompt]
    lines.extend(f"{letter}. {choice}" for letter, choice in zip(ascii_uppercase, question.choices))
    return "\n".join(lines)


def hint(question, lang="en"):
    """Return a category-based hint without consulting answer data."""
    return (_HINTS_BN if lang == "bn" else _HINTS)[question.category]


def grade(question, response):
    """Evaluate a response; release the explanation only on a valid submission."""
    if not isinstance(response, str) or not response.strip():
        return Grade(submitted=False, status="unsubmitted")
    if not question.objective:
        return Grade(submitted=True, status="self_assessment", explanation=question._explanation,
                     explanation_bn=question._explanation_bn)
    selected = _choice_label(question.choices, response)
    if selected is None:
        return Grade(submitted=False, status="invalid_choice")
    correct = selected == question._answer
    explanation = question._explanation or f"Correct choice: {question._answer}."
    return Grade(submitted=True, status="correct" if correct else "incorrect",
                 correct=correct, explanation=explanation, selected=selected,
                 explanation_bn=question._explanation_bn)


def score(results):
    """Count scored, ungraded, and unsubmitted results separately."""
    correct = total = ungraded = unsubmitted = 0
    for result in results:
        if not result.submitted:
            unsubmitted += 1
        elif result.correct is None:
            ungraded += 1
        else:
            total += 1
            correct += int(result.correct)
    return Score(correct, total, ungraded, unsubmitted)
