"""Single-learner Telegram controller; use only in the configured private DM."""
from datetime import datetime
from zoneinfo import ZoneInfo

from automation.assessment import format_question, grade, hint, questions
from automation.lessons import MODE_LABELS, lesson_url
from automation.telegram_delivery import format_lesson

HELP = """Learning assistant
/start · /today · /roadmap · /resources · /dataset · /practice
/quiz · /hint · /answer A · /interview · /revision · /revise TOPIC pass|retry
/mode quick|standard|deep · /practiced [commit URL] · /assessed yes · /done
/progress · /report · /github · /calendar · /revisit TOPIC · /pause · /resume · /help
Practice and qualitative assessments are self-confirmed. /done checks mastery; it never bypasses it."""


def bullets(values):
    return "\n".join(f"• {v}" for v in values) or "None listed."


def plain_pairs(data):
    return "\n".join(f"{key.replace('_', ' ').title()}: {value}" for key, value in data.items())


class Bot:
    def __init__(self, engine, modules, chat_id, ref, delivery_time=None):
        self.engine = engine
        self.modules = modules
        self.chat_id = int(chat_id)
        self.ref = ref
        self.delivery_time = delivery_time
        self.quiz = None
        self.quiz_index = 0
        self.responses = {}
        self.quiz_topic = None

    def handle_update(self, update):
        message = update.get("message") or {}
        chat = message.get("chat") or {}
        sender = message.get("from") or {}
        if (chat.get("type") != "private" or chat.get("id") != self.chat_id
                or sender.get("id") != self.chat_id or sender.get("is_bot")):
            return None
        text = message.get("text")
        if not isinstance(text, str) or not text.startswith("/"):
            return None
        command, _, args = text.strip().partition(" ")
        if "@" in command:
            return None
        try:
            return self.command(command.lower(), args.strip())
        except ValueError as error:
            return str(error)

    def _show_quiz_item(self):
        if self.quiz_index >= len(self.quiz):
            return ("Assessment review complete. Check your own answers and implementation against the "
                    "lesson. If satisfied, use /assessed yes. Objective answers are checked separately.")
        return f"Question {self.quiz_index + 1}/{len(self.quiz)}\n{format_question(self.quiz[self.quiz_index])}"

    def command(self, cmd, arg=""):
        e = self.engine
        current = e.current()
        if cmd == "/start":
            return "Ready. Your existing progress was not reset.\n\n" + HELP
        if cmd == "/help":
            return HELP
        if cmd == "/mode":
            if not arg:
                return f"Current mode: {MODE_LABELS[e.mode()]}.\nUse /mode quick, /mode standard or /mode deep."
            if arg not in MODE_LABELS:
                return "Use /mode quick, /mode standard or /mode deep."
            e.set_mode(arg)
            return f"Mode: {MODE_LABELS[arg]}. It does not change your current topic."
        if cmd in {"/pause", "/resume"}:
            e.set_paused(cmd == "/pause")
            return "Scheduled delivery paused; progress preserved." if e.paused() else "Delivery resumed; progress preserved."
        if cmd == "/roadmap":
            return "Curriculum\n" + "\n".join(f"• {m.replace('-', ' ').title()}: {len(rows)}" for m, rows in self.modules)
        if cmd == "/progress":
            data = e.status()
            return plain_pairs({key: value for key, value in data.items() if key not in {"streak", "current"}}) + (
                f"\nCurrent: {current['topic_id']} · {current['title']}" if current else "\nAll curriculum topics completed.")
        if cmd == "/report":
            r = e.weekly()
            lines = [f"Weekly learning · {r['start']} to {r['end']}",
                     f"Completed: {len(r['completed'])} · Practice: {len(r['practices'])} "
                     f"· Revisions: {len(r['revision_results'])} · Due: {len(r['due'])}",
                     f"Current: {r['current_topic'] or 'curriculum complete'}"]
            for module, result in r["modules"].items():
                if result["completed"] or (current and current["topic_id"].startswith(module + "-")):
                    lines.append(f"{module}: {result['completed']}/{result['total']} ({result['percent']:g}%)")
            for row in r["completed"][-10:]:
                score = row["assessment_score"]
                desc = "self-assessed" if score is None else f"{score:.0%} objective"
                lines.append(f"Completed {row['topic_id']} · {desc}")
            for row in r["practices"][-10:]:
                if row["practice_url"]:
                    lines.append(f"{row['topic_id']} practice: {row['practice_url']}")
            for row in r["weak_concepts"][:5]:
                lines.append(f"Recall: {row['topic_id']} · {row['prompt']}")
            if r["revision_results"]:
                passed = sum(item["success"] for item in r["revision_results"])
                lines.append(f"Revisions passed: {passed}; retry: {len(r['revision_results']) - passed}.")
            return "\n".join([*lines, r["priority"]])
        if cmd == "/revision":
            due = e.due()
            return ("Due revision (up to 5)\n" + "\n".join(
                f"• {row['topic_id']} {row['title']} ({row['due_date']})" for row in due[:5]) +
                "\nOpen a due lesson with /revisit TOPIC. Recall one concept, redo a coding challenge, "
                "and compare your explanation with the source. Save with /revise TOPIC pass or retry.") if due else "No revision is due."
        if cmd == "/revise":
            parts = arg.split()
            if len(parts) != 2 or parts[1] not in {"pass", "retry"}:
                return "Use /revise TOPIC pass or /revise TOPIC retry."
            due = e.revision(parts[0], parts[1] == "pass")
            return f"Revision saved. Next due: {due}." if due else "Revision saved. Planned review series complete."
        if cmd == "/calendar":
            now = datetime.now(ZoneInfo("Asia/Dhaka"))
            slot = f"\nDaily delivery time: {self.delivery_time} Asia/Dhaka." if self.delivery_time else "\nScheduled delivery is off."
            return f"Local date: {now:%Y-%m-%d} (Asia/Dhaka).{slot}\nNo Google Calendar event is created by this command."
        if cmd == "/revisit":
            lesson = next((row for _, rows in self.modules for row in rows if row["topic_id"] == arg), None)
            return format_lesson(lesson, e.mode(), lesson_url(arg, self.ref)) if lesson else "Use /revisit TOPIC with a valid topic ID."
        if not current:
            return "All topics are complete. Use /revision or /revisit TOPIC to review."
        tid = current["topic_id"]
        url = lesson_url(tid, self.ref)
        res = current["resources"]
        if cmd == "/today":
            return format_lesson(current, e.mode(), url)
        if cmd == "/github":
            return url
        if cmd == "/resources":
            videos = [res["primary_video"], *res["alternative_videos"]]
            return bullets(f"{r['title']}: {r['url']}" for r in videos + res["readings"])
        if cmd == "/dataset":
            return bullets(f"{r['title']}: {r.get('url') or r.get('instructions')}" for r in res["datasets"])
        if cmd == "/practice":
            return "Implementation\n" + bullets(current["practice"]["tasks"]) + "\n\nAcceptance criteria\n" + bullets(current["practice"]["acceptance_criteria"])
        if cmd == "/interview":
            return bullets(current["assessment"]["interview"])
        if cmd == "/quiz":
            self.quiz = questions(current)
            self.quiz_index = 0
            self.responses = {}
            self.quiz_topic = tid
            return self._show_quiz_item()
        if cmd in {"/hint", "/answer"}:
            if self.quiz_topic != tid or not self.quiz or self.quiz_index >= len(self.quiz):
                return "Start the current lesson assessment with /quiz."
            q = self.quiz[self.quiz_index]
            if cmd == "/hint":
                return hint(q)
            result = grade(q, arg)
            if not result.submitted:
                return "No valid answer recorded. Enter an option or your own answer."
            # Raw free text is never stored; only objective selections are retained for scoring.
            if result.correct is not None:
                self.responses[self.quiz_index + 1] = arg
            self.quiz_index += 1
            verdict = "Correct. " if result.correct is True else "Incorrect. " if result.correct is False else "Self-assessed. "
            return verdict + (result.explanation or "No automatic score.") + "\n\n" + self._show_quiz_item()
        if cmd == "/practiced":
            e.confirm_practice(arg or None)
            return "Practice confirmed by you. Run /done after assessment."
        if cmd == "/assessed":
            if arg.lower() != "yes" or self.quiz_topic != tid or self.quiz_index != len(self.quiz or ()):
                return "Finish /quiz and review your work, then use /assessed yes."
            e.confirm_assessment(self.responses)
            return "Assessment recorded. /done checks the completion requirements."
        if cmd == "/done":
            finished = e.complete()
            self.quiz = None
            self.quiz_topic = None
            self.responses = {}
            nxt = e.current()
            return f"Completed {finished['title']}. " + (f"Next: {nxt['title']}." if nxt else "All topics complete.")
        return "Unknown command. Use /help."
