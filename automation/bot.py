"""Single-learner Telegram controller; use only in the configured private DM."""
from datetime import datetime

from automation.assessment import format_question, grade, hint, questions
from automation.heatmap import format_heatmap
from automation.lessons import MODE_LABELS, lesson_url
from automation.telegram_delivery import format_lesson
from automation.notifications import DHAKA, LABELS, Preferences

HELP = """Learning assistant
/start · /today · /roadmap · /resources · /dataset · /practice
/quiz · /hint · /answer A · /interview · /revision · /revise TOPIC pass|retry
/postpone TOPIC [DAYS] · /defer · /return [TOPIC]
/mode quick|standard|deep · /practiced [commit URL] · /assessed yes · /next
/progress · /report · /heatmap [log [TOPIC]] · /github · /calendar · /revisit TOPIC
/settings · /rest · /snooze 2h · /pause · /resume · /help
Practice and qualitative assessments are self-confirmed. /next checks mastery; it never bypasses it."""


def bullets(values):
    return "\n".join(f"• {v}" for v in values) or "None listed."


def plain_pairs(data):
    return "\n".join(f"{key.replace('_', ' ').title()}: {value}" for key, value in data.items())


class Bot:
    def __init__(self, engine, modules, chat_id, ref, *, preferences=None, now=None):
        self.engine = engine
        self.modules = modules
        self.chat_id = int(chat_id)
        self.ref = ref
        self.preferences = preferences or Preferences(engine)
        self.now = now or (lambda: datetime.now(DHAKA))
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

    def _configure(self, arg):
        prefs = self.preferences
        words = arg.split()
        if not words:
            state = prefs.get()
            lines = [f"Notifications: {LABELS[state['mode']]}",
                     "/settings demand · /settings gentle HH:MM · /settings scheduled HH:MM",
                     "/settings revisions on|off · /settings intention NUMBER|off"]
            if state["local_time"]:
                lines.insert(1, f"Time: {state['local_time']} Asia/Dhaka")
            lines.append("Weekly intention: " + str(self.engine.weekly_intention() or "off") + " (optional)")
            return "\n".join(lines)
        if words[0] in LABELS and len(words) <= 2:
            prefs.set_mode(words[0], words[1] if len(words) == 2 else None)
            return f"Notifications set to {LABELS[words[0]]}. This doesn't change your topic."
        if len(words) == 2 and words[0] == "revisions" and words[1] in ("on", "off"):
            prefs.revision_hints(words[1] == "on")
            return f"Optional revision hints {words[1]}. No separate reminders are sent."
        if len(words) == 2 and words[0] == "intention" and (words[1] == "off" or words[1].isdecimal()):
            self.engine.set_weekly_intention(None if words[1] == "off" else int(words[1]))
            return "Weekly intention saved. It never changes the curriculum or acts as a deadline."
        return "Use /settings to see notification and weekly intention options."

    def _load_quiz(self, current, *, start=False, reset=False):
        saved = self.preferences.load_quiz(current)
        if saved is None and not start:
            self.quiz = None
            self.quiz_topic = None
            return False
        self.quiz = questions(current)
        self.quiz_topic = current["topic_id"]
        self.quiz_index, self.responses = (0, {}) if reset or saved is None else saved
        if reset or saved is None:
            self.preferences.save_quiz(current, 0, {})
        return True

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
        if cmd == "/settings":
            return self._configure(arg)
        if cmd == "/pause":
            e.set_paused(True)
            return "Reminders paused. You can still study on demand."
        if cmd == "/resume":
            self.preferences.resume()
            return "Rest, snooze and pause cleared. Your topic and notification preference are unchanged."
        if cmd == "/rest":
            self.preferences.rest(self.now())
            return "Rest day set. No reminders today; nothing to catch up on."
        if cmd == "/snooze":
            until = self.preferences.snooze(self.now(), arg or "2h")
            return f"Reminders snoozed until {until:%d %b %H:%M} Asia/Dhaka. Your topic stays the same."
        if cmd == "/defer":
            lesson = e.defer_current()
            return f"Set aside {lesson['title']}. Use /return when you'd like to pick it back up."
        if cmd == "/return":
            if arg == "list":
                return "Set-aside topics (no deadlines)\n" + bullets(
                    f"{lesson['topic_id']} · {lesson['title']}" for lesson in e.deferred())
            lesson = e.resume_topic(arg or None)
            return f"Active topic: {lesson['title']}." if lesson else "No topic is active. Use /today to check."
        if cmd == "/roadmap":
            return "Curriculum\n" + "\n".join(f"• {m.replace('-', ' ').title()}: {len(rows)}" for m, rows in self.modules)
        if cmd == "/heatmap":
            if not arg:
                return format_heatmap(e.activity_heatmap())
            parts = arg.split()
            if parts[0].lower() != "log" or len(parts) > 2:
                return "Use /heatmap to view activity or /heatmap log [TOPIC] to record study."
            saved = e.record_study(parts[1] if len(parts) == 2 else None)
            return ("Study recorded privately. Your topic and reminders are unchanged."
                    if saved else "This topic's study is already recorded for today.")
        if cmd == "/progress":
            data = e.status()
            return plain_pairs({key: value for key, value in data.items() if key in {"mode", "paused", "total", "completed"}}) + (
                f"\nCurrent: {current['topic_id']} · {current['title']}" if current else ("\nNo active topic. Use /return to pick up a topic you set aside."
                                 if e.deferred() else "\nAll curriculum topics completed."))
        if cmd == "/report":
            r = e.weekly()
            lines = [f"Weekly learning · {r['start']} to {r['end']}",
                     f"Completed: {len(r['completed'])} · Practice: {len(r['practices'])} "
                     f"· Revisions: {len(r['revision_results'])}",
                     f"Current: {r['current_topic'] or ('topics set aside' if e.deferred() else 'curriculum complete')}"]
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
            if r.get("weekly_intention") is not None:
                lines.append(f"Optional intention: {r['weekly_intention']} study sessions this week.")
            return "\n".join([*lines, r["priority"]])
        if cmd == "/revision":
            due = e.due()
            return ("Optional revision · up to three topics\n" + "\n".join(
                f"• {row['topic_id']} {row['title']}" for row in due) +
                "\nOpen a due lesson with /revisit TOPIC. Recall one concept, redo a coding challenge, "
                "and compare your explanation with the source. Save with /revise TOPIC pass or retry.") if due else "No revision is due."
        if cmd == "/postpone":
            parts = arg.split()
            if len(parts) not in (1, 2) or (len(parts) == 2 and not parts[1].isdecimal()):
                return "Use /postpone TOPIC [DAYS]."
            date = e.postpone_revision(parts[0], int(parts[1]) if len(parts) == 2 else 7)
            return f"Revision set aside until {date}."
        if cmd == "/revise":
            parts = arg.split()
            if len(parts) != 2 or parts[1] not in {"pass", "retry"}:
                return "Use /revise TOPIC pass or /revise TOPIC retry."
            due = e.revision(parts[0], parts[1] == "pass")
            return f"Revision saved. Next due: {due}." if due else "Revision saved. Planned review series complete."
        if cmd == "/calendar":
            return ("Calendar study blocks are optional and silent by default. "
                    "This command doesn't create or move events.")
        if cmd == "/revisit":
            lesson = next((row for _, rows in self.modules for row in rows if row["topic_id"] == arg), None)
            return format_lesson(lesson, e.mode(), lesson_url(arg, self.ref)) if lesson else "Use /revisit TOPIC with a valid topic ID."
        if not current:
            return ("No active topic. Use /return to pick up a topic you set aside."
                    if e.deferred() else "All topics are complete. Use /revision or /revisit TOPIC to review.")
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
            self._load_quiz(current, start=True, reset=arg == "reset")
            return self._show_quiz_item()
        if cmd in {"/hint", "/answer"}:
            if not self._load_quiz(current) or not self.quiz or self.quiz_index >= len(self.quiz):
                return "Start the current lesson assessment with /quiz."
            q = self.quiz[self.quiz_index]
            if cmd == "/hint":
                return hint(q)
            result = grade(q, arg)
            if not result.submitted:
                return "No valid answer recorded. Enter an option or your own answer."
            # Raw free text is never stored; only objective selections are retained for scoring.
            if result.correct is not None:
                self.responses[str(self.quiz_index + 1)] = result.selected
            self.quiz_index += 1
            self.preferences.save_quiz(current, self.quiz_index, self.responses)
            verdict = "Correct. " if result.correct is True else "Incorrect. " if result.correct is False else "Self-assessed. "
            return verdict + (result.explanation or "No automatic score.") + "\n\n" + self._show_quiz_item()
        if cmd == "/practiced":
            e.confirm_practice(arg or None)
            return "Practice confirmed by you. Use /next after assessment."
        if cmd == "/assessed":
            if arg.lower() != "yes" or not self._load_quiz(current) or self.quiz_index != len(self.quiz or ()):
                return "Finish /quiz and review your work, then use /assessed yes."
            try:
                e.confirm_assessment(self.responses)
            except ValueError as exc:
                return f"{exc} Use /quiz reset for another attempt."
            return "Assessment recorded. /next checks the completion requirements."
        if cmd in {"/done", "/next"}:
            finished = e.complete()
            self.preferences.clear_quiz(finished)
            self.quiz = None
            self.quiz_topic = None
            self.responses = {}
            nxt = e.current()
            return f"Completed {finished['title']}. " + (f"Next: {nxt['title']}." if nxt else ("No active topic. Use /return to pick up a topic you set aside."
                                                                     if e.deferred() else "All topics complete."))
        return "Unknown command. Use /help."
