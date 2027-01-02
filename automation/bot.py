"""Single-learner Telegram controller; use only in the configured private DM."""
from datetime import datetime

from automation.github_coach import GitHubCoach
from automation.coach_messages import event_report, navigation_note, overview_text, related_text, topic_report, tracking_status
from automation.assessment import format_question, grade, hint, questions
from automation.heatmap import format_heatmap
from automation.lessons import MODE_LABELS, lesson_url
from automation.telegram_delivery import format_lesson, format_video
from automation.bot_i18n import PAIRS_BN, MODE_BN, LABELS_BN, error_bn, priority_bn
from automation.telegram_commands import help_text
from automation.notifications import DHAKA, LABELS, Preferences

HELP = help_text("en")
MODULE_ALIASES = {"ml": "machine-learning", "dl": "deep-learning", "cv": "computer-vision",
                  "python": "foundations", "ai": "applied-ai"}



def bullets(values, empty="None listed."):
    return "\n".join(f"• {v}" for v in values) or empty


def plain_pairs(data):
    return "\n".join(f"{key.replace('_', ' ').title()}: {value}" for key, value in data.items())


class Bot:
    def __init__(self, engine, modules, chat_id, ref, *, preferences=None, now=None, coach=None):
        self.engine = engine
        self.modules = modules
        self.chat_id = int(chat_id)
        self.ref = ref
        self.preferences = preferences or Preferences(engine)
        self.now = now or (lambda: datetime.now(DHAKA))
        self.coach = coach or GitHubCoach(engine, modules)
        self.quiz = None
        self.quiz_index = 0
        self.responses = {}
        self.quiz_topic = None
        # Plain text is an answer only after this process explicitly showed a
        # pending question. Saved attempts survive worker restarts; /quiz rearms.
        self.quiz_reply_context = None

    def handle_update(self, update):
        message = update.get("message") or {}
        chat = message.get("chat") or {}
        sender = message.get("from") or {}
        if (chat.get("type") != "private" or chat.get("id") != self.chat_id
                or sender.get("id") != self.chat_id or sender.get("is_bot")):
            return None
        text = message.get("text")
        if not isinstance(text, str) or not text.strip():
            return None
        text = text.strip()
        if not text.startswith("/"):
            current = self.engine.current()
            # Do not turn unrelated chat text into a quiz attempt. Only the
            # current, explicitly displayed pending question may consume it.
            if not current or not self._load_quiz(current) or self.quiz_index >= len(self.quiz):
                return None
            context = (current["topic_id"], self.quiz_index)
            if self.quiz_reply_context != context:
                return self._ui(
                    "Your quiz is saved. Use /quiz to resume, or /answer YOUR ANSWER. This message was not recorded as an answer.",
                    "তোমার কুইজ সেভ আছে। /quiz লিখে আবার প্রশ্ন খোলো, অথবা /answer দিয়ে উত্তর দাও। এই মেসেজটি উত্তর হিসেবে সেভ হয়নি।")
            if text.casefold() in {"next", "skip", "পরেরটা", "পরের প্রশ্ন"}:
                return self._ui(
                    "Answer the current question to receive the next one. Use /hint for help or /quiz pause to continue later.",
                    "বর্তমান প্রশ্নের উত্তর দিলেই পরের প্রশ্ন আসবে। সাহায্যের জন্য /hint, পরে করতে /quiz pause লিখো।") + "\n\n" + self._show_quiz_item()
            command, args = "/answer", text
        else:
            # Split on arbitrary whitespace so /answer on its own line followed
            # by a multi-line response works as an ordinary answer.
            parts = text.split(maxsplit=1)
            command = parts[0].lower()
            args = parts[1].strip() if len(parts) > 1 else ""
            if "@" in command:
                return None
        try:
            return self.command(command, args)
        except ValueError as error:
            if command in {"/next", "/done"} and str(error) == "Confirm both practice and assessment before completing the lesson.":
                return self._next_requirements()
            return error_bn(str(error)) if self.lang == "bn" else str(error)

    @property
    def lang(self):
        return self.preferences.language()

    def _ui(self, en, bn):
        return bn if self.lang == "bn" else en

    def _bullets(self, values):
        return bullets(values, self._ui("None listed.", "কিছু তালিকাভুক্ত নেই।"))

    def _mode(self, value):
        return (MODE_BN if self.lang == "bn" else MODE_LABELS)[value]

    def _notification(self, value):
        return (LABELS_BN if self.lang == "bn" else LABELS)[value]

    def _configure(self, arg):
        prefs = self.preferences
        words = arg.split()
        if not words:
            state = prefs.get()
            lines = [self._ui(f"Notifications: {self._notification(state['mode'])}", f"নোটিফিকেশন: {self._notification(state['mode'])}"),
                     "/settings demand · /settings gentle HH:MM · /settings scheduled HH:MM",
                     "/settings revisions on|off · /settings intention NUMBER|off"]
            if state["local_time"]:
                lines.insert(1, self._ui(f"Time: {state['local_time']} Asia/Dhaka", f"সময়: {state['local_time']} Asia/Dhaka"))
            intention = self.engine.weekly_intention()
            if self.lang == "bn":
                lines[1 if not state["local_time"] else 2:] = [
                    "রিমাইন্ডার: /settings demand · /settings gentle HH:MM · /settings scheduled HH:MM",
                    "রিভিশনের ইঙ্গিত: /settings revisions on|off",
                    "সাপ্তাহিক লক্ষ্য: /settings intention NUMBER|off",
                    f"বর্তমান সাপ্তাহিক লক্ষ্য (ঐচ্ছিক): {intention or 'বন্ধ'}",
                ]
            else:
                lines.append("Weekly intention: " + str(intention or "off") + " (optional)")
            lines.append(self._ui("Coach: " + ("on" if prefs.coach_enabled() else "off") + " · /settings coach on|off",
                                  "শেখার Coach: " + ("চালু" if prefs.coach_enabled() else "বন্ধ") + " · /settings coach on|off"))
            return "\n".join(lines)
        if len(words) == 2 and words[0] == "coach" and words[1] in ("on", "off"):
            prefs.set_coach(words[1] == "on")
            return self._ui("Coach enabled for 07:00 scheduled mode: 07:00, 12:00, 17:00, 21:00. Practice changes may prompt a separate update every 30 minutes in daytime." if prefs.coach_enabled() else "Coach automatic checks off. Existing reminder mode is preserved.",
                            "Coach চালু: 07:00 scheduled মোডে সকাল ৭টা, দুপুর ১২টা, বিকেল ৫টা ও রাত ৯টায় reminder। দিনের বেলায় নতুন practice push-এর জন্য প্রতি ৩০ মিনিটে check।" if prefs.coach_enabled() else "Coach-এর স্বয়ংক্রিয় check বন্ধ। আগের reminder মোড ঠিক আছে।")
        if words[0] in LABELS and len(words) <= 2:
            prefs.set_mode(words[0], words[1] if len(words) == 2 else None)
            return self._ui(f"Notifications set to {self._notification(words[0])}. This doesn't change your topic.", f"নোটিফিকেশন মোড: {self._notification(words[0])}। তোমার বর্তমান টপিক বদলায়নি।")
        if len(words) == 2 and words[0] == "revisions" and words[1] in ("on", "off"):
            prefs.revision_hints(words[1] == "on")
            return self._ui(f"Optional revision hints {words[1]}. No separate reminders are sent.", f"ঐচ্ছিক রিভিশনের ইঙ্গিত: {self._ui(words[1], 'চালু' if words[1] == 'on' else 'বন্ধ')}। আলাদা রিমাইন্ডার পাঠানো হবে না।")
        if len(words) == 2 and words[0] == "intention" and (words[1] == "off" or words[1].isdecimal()):
            self.engine.set_weekly_intention(None if words[1] == "off" else int(words[1]))
            return self._ui("Weekly intention saved. It never changes the curriculum or acts as a deadline.", "সাপ্তাহিক লক্ষ্য সেভ হয়েছে। এটি ডেডলাইন নয় এবং কারিকুলাম বদলাবে না।")
        return self._ui("Use /settings to see notification and weekly intention options.", "নোটিফিকেশন ও সাপ্তাহিক লক্ষ্যের অপশন দেখতে /settings লিখো।")

    def _report_bn(self, r, current):
        inactive = "টপিক পরে রাখা আছে" if self.engine.deferred() else "কারিকুলাম শেষ"
        lines = [f"সাপ্তাহিক পড়াশোনা · {r['start']} থেকে {r['end']}",
                 f"শেষ: {len(r['completed'])} · অনুশীলন: {len(r['practices'])} · রিভিশন: {len(r['revision_results'])}",
                 f"বর্তমান টপিক: {r['current_topic'] or inactive}"]
        for module, result in r["modules"].items():
            if result["completed"] or (current and current["topic_id"].startswith(module + "-")):
                lines.append(f"{module}: {result['completed']}/{result['total']} ({result['percent']:g}%)")
        for row in r["completed"][-10:]:
            score = row["assessment_score"]
            desc = "নিজে যাচাই" if score is None else f"কুইজ স্কোর {score:.0%}"
            lines.append(f"শেষ: {row['topic_id']} · {desc}")
        for row in r["practices"][-10:]:
            if row["practice_url"]:
                lines.append(f"{row['topic_id']} অনুশীলন: {row['practice_url']}")
        for row in r["weak_concepts"][:5]:
            lines.append(f"মনে করে দেখো: {row['topic_id']} · {row['prompt']}")
        if r["revision_results"]:
            passed = sum(item["success"] for item in r["revision_results"])
            lines.append(f"রিভিশন সফল: {passed}; আবার চেষ্টা: {len(r['revision_results']) - passed}।")
        if r.get("weekly_intention") is not None:
            lines.append(f"ঐচ্ছিক লক্ষ্য: এই সপ্তাহে {r['weekly_intention']}টি পড়ার সেশন।")
        return "\n".join([*lines, priority_bn(r["priority"])])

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
            self.quiz_reply_context = None
            return self._ui(
                "Assessment review complete. Check your own answers and implementation against the "
                "lesson. If satisfied, use /assessed yes. Objective answers are checked separately. "
                "Confirm actual practice with /practiced, then /next.",
                "কুইজ শেষ। লেসনের সঙ্গে নিজের উত্তর ও কোড মিলিয়ে নাও। ঠিক থাকলে /assessed yes লিখো। "
                "বিকল্পভিত্তিক প্রশ্নের উত্তর আলাদাভাবে যাচাই হয়। "
                "কোডিং অনুশীলন সত্যিই শেষ হলে /practiced লিখে /next দাও।")
        self.quiz_reply_context = (self.quiz_topic, self.quiz_index)
        header = self._ui("Question", "প্রশ্ন")
        q = self.quiz[self.quiz_index]
        how = (self._ui("Reply with a choice letter (A/B/…) or /answer A.",
                        "সরাসরি অপশনের অক্ষর (A/B/…) পাঠাও, অথবা /answer A লিখো।") if q.objective else
               self._ui("Reply in your own words (or use /answer YOUR ANSWER).",
                        "নিজের ভাষায় সরাসরি উত্তর পাঠাও, অথবা /answer দিয়ে উত্তর লিখো।"))
        footer = self._ui("The next question appears automatically. /hint · /quiz pause",
                          "উত্তর দিলেই পরের প্রশ্ন আসবে। /hint · /quiz pause")
        return f"{header} {self.quiz_index + 1}/{len(self.quiz)}\n{format_question(q)}\n\n{how}\n{footer}"

    def _next_requirements(self):
        """Explain the actual unmet gates; never mark a topic complete here."""
        status = self.engine.status()
        current = status["current"]
        lines = [self._ui("Confirm both practice and assessment before completing the lesson.",
                          "পরের টপিকে যাওয়ার আগে যা বাকি:")]
        lines.append(self._ui("Practice: confirmed." if status["practice_confirmed"] else
                              "Practice: run and check your work, then use /practiced.",
                              "অনুশীলন: নিশ্চিত হয়েছে।" if status["practice_confirmed"] else
                              "অনুশীলন: কোড চালিয়ে যাচাই করলে /practiced লিখো।"))
        pending = False
        if status["assessment_confirmed"]:
            lines.append(self._ui("Assessment: confirmed.", "কুইজ ও যাচাই: নিশ্চিত হয়েছে।"))
        elif current and self._load_quiz(current):
            count = len(self.quiz)
            pending = self.quiz_index < count
            lines.append(self._ui(
                f"Quiz: {self.quiz_index}/{count} answered. Finish the questions." if pending else
                "Quiz answered. Review your work and use /assessed yes (or /quiz reset to retry a failed objective quiz).",
                f"কুইজ: {self.quiz_index}/{count} উত্তর দেওয়া হয়েছে। বাকি প্রশ্ন শেষ করো।" if pending else
                "কুইজের উত্তর দেওয়া হয়েছে। নিজের কাজ যাচাই করে /assessed yes লিখো (স্কোর কম হলে /quiz reset)।"))
        else:
            lines.append(self._ui("Assessment: use /quiz, answer the questions, then /assessed yes.",
                                  "কুইজ: /quiz দিয়ে শুরু করো, প্রশ্নের উত্তর দিয়ে /assessed yes লিখো।"))
        lines.append(self._ui("Not ready? /defer sets this topic aside without completing it.",
                              "এখন প্রস্তুত না হলে /defer দিয়ে টপিকটি অসম্পূর্ণ অবস্থায় পরে রাখো।"))
        if pending:
            lines.extend(("", self._show_quiz_item()))
        return "\n".join(lines)

    def _topic_line(self, row):
        if row["completed"]:
            status = self._ui("Completed", "সম্পন্ন")
        elif row["deferred"]:
            status = self._ui("Set aside · incomplete", "পরে রাখা · অসম্পূর্ণ")
        elif row["started"]:
            status = self._ui("In progress · incomplete", "চলছে · অসম্পূর্ণ")
        else:
            status = self._ui("Not completed", "সম্পন্ন হয়নি")
        if row["active"]:
            status += self._ui(" · Current", " · বর্তমান")
        return f"• {row['topic_id']} | {row['title']} | {status}"

    def _topics(self, arg):
        rows = self.engine.topic_catalog()
        if not arg:
            lines = [self._ui("Curriculum modules", "কারিকুলামের মডিউল")]
            for module, lessons in self.modules:
                done = sum(row["completed"] for row in rows if row["module"] == module)
                alias = next((key for key, value in MODULE_ALIASES.items() if value == module), module)
                lines.append(f"• {module.replace('-', ' ').title()} — {done}/{len(lessons)} · /topics {alias}")
            return "\n".join(lines)
        module = "-".join(arg.casefold().split())
        module = MODULE_ALIASES.get(module, module)
        matches = [row for row in rows if row["module"] == module]
        if not matches:
            return self._ui("Unknown module. Use /topics to see the module IDs.", "মডিউলটি পাওয়া যায়নি। মডিউলের আইডি দেখতে /topics লিখো।")
        return "\n".join([module.replace("-", " ").title(), *(self._topic_line(row) for row in matches),
                          self._ui("Open a topic: /goto TOPIC_ID", "টপিক খুলতে: /goto TOPIC_ID")])

    def _search(self, arg):
        if not arg:
            return self._ui("Use /search KEYWORD, for example /search linear regression.", "/search KEYWORD লিখো, যেমন /search linear regression।")
        terms = arg.casefold().split()
        rows = self.engine.topic_catalog()
        matches = [row for row in rows if all(term in (row["title"] + " " + row["topic_id"] + " " + row["module"].replace("-", " ")).casefold() for term in terms)]
        if not matches:
            return self._ui("No topics matched. Try another keyword.", "কোনো টপিক মেলেনি। অন্য keyword দিয়ে চেষ্টা করো।")
        return "\n".join([self._ui(f"Search results: {len(matches)}", f"খুঁজে পাওয়া টপিক: {len(matches)}"),
                          *(self._topic_line(row) for row in matches),
                          self._ui("Open a topic: /goto TOPIC_ID", "টপিক খুলতে: /goto TOPIC_ID")])

    def _navigation_result(self, lesson):
        # Discard only process-local quiz variables; stored per-topic attempts remain intact.
        self.quiz, self.quiz_index, self.responses, self.quiz_topic = None, 0, {}, None
        self.quiz_reply_context = None
        name = f"{lesson['topic_id']} · {lesson['title']}"
        if self.engine.is_completed(lesson["topic_id"]):
            return self._ui(f"Active review: {name}. Already completed; progress is unchanged. Use /today or /back.",
                            f"বর্তমান রিভিশন: {name}। আগেই সম্পন্ন হয়েছে; অগ্রগতি বদলায়নি। /today বা /back লিখো।")
        return self._ui(f"Active topic: {name}. Previous topics remain unchanged. Use /today to study or /back to return.",
                        f"বর্তমান টপিক: {name}। আগের টপিকের অগ্রগতি বদলায়নি। পড়তে /today, ফিরতে /back লিখো।")

    def command(self, cmd, arg=""):
        # Other commands leave the saved quiz intact but end conversational
        # answer capture, avoiding accidental submissions on topic switches.
        if cmd not in {"/quiz", "/answer", "/hint", "/next", "/done"}:
            self.quiz_reply_context = None
        e = self.engine
        current = e.current()
        if cmd == "/language":
            if not arg:
                return self._ui("Language: English. Use /language bn or /language en.",
                                "ভাষা: বাংলা। বদলাতে /language bn বা /language en লিখো।")
            if arg not in {"bn", "en"}:
                return self._ui("Use /language bn or /language en.", "/language bn বা /language en লিখো।")
            self.preferences.set_language(arg)
            return self._ui("Interface language set to English.", "ইন্টারফেসের ভাষা বাংলা করা হয়েছে।")
        if cmd == "/start":
            return self._ui("Ready. Your existing progress was not reset.", "প্রস্তুত। তোমার আগের অগ্রগতি ঠিক আছে।") + "\n\n" + (help_text(self.lang) if self.lang == "bn" else HELP)
        if cmd == "/help":
            return help_text(self.lang) if self.lang == "bn" else HELP
        if cmd == "/topics":
            return self._topics(arg)
        if cmd == "/search":
            return self._search(arg)
        if cmd == "/goto":
            lesson = e.goto_topic(arg.casefold())
            note = navigation_note(self.coach, current, lesson, self.lang)
            return self._navigation_result(lesson) + ("\n\n" + note if note else "")
        if cmd == "/back":
            if arg:
                return self._ui("Use /back without arguments.", "শুধু /back লিখো।")
            lesson = e.back_topic()
            if not lesson:
                return self._ui("No previous topic in navigation history.", "ফিরে যাওয়ার মতো আগের টপিক নেই।")
            note = navigation_note(self.coach, current, lesson, self.lang)
            return self._navigation_result(lesson) + ("\n\n" + note if note else "")
        if cmd == "/heatmap":
            if not arg:
                return format_heatmap(e.activity_heatmap(), lang=self.lang)
            parts = arg.split()
            if parts[0].lower() != "log" or len(parts) > 2:
                return self._ui("Use /heatmap to view activity or /heatmap log [TOPIC] to record study.", "শেখার রেকর্ড দেখতে /heatmap, পড়া নথিভুক্ত করতে /heatmap log [TOPIC] লিখো।")
            saved = e.record_study(parts[1] if len(parts) == 2 else None)
            return self._ui("Study recorded privately. Your topic and reminders are unchanged.", "পড়ার রেকর্ড ব্যক্তিগতভাবে সেভ হয়েছে। বর্তমান টপিক ও রিমাইন্ডার বদলায়নি।") if saved else self._ui("This topic's study is already recorded for today.", "আজ এই টপিকের পড়া আগেই সেভ হয়েছে।")
        if cmd == "/mode":
            if not arg:
                return self._ui(f"Current mode: {self._mode(e.mode())}.\nUse /mode quick, /mode standard or /mode deep.", f"বর্তমান মোড: {self._mode(e.mode())}।\n/mode quick, /mode standard বা /mode deep লিখো।")
            if arg not in MODE_LABELS:
                return self._ui("Use /mode quick, /mode standard or /mode deep.", "/mode quick, /mode standard বা /mode deep লিখো।")
            e.set_mode(arg)
            return self._ui(f"Mode: {self._mode(arg)}. It does not change your current topic.", f"মোড: {self._mode(arg)}। বর্তমান টপিক বদলায়নি।")
        if cmd == "/settings":
            return self._configure(arg)
        if cmd == "/pause":
            e.set_paused(True)
            return self._ui("Reminders paused. You can still study on demand.", "রিমাইন্ডার থামানো হয়েছে। চাইলে এখনো নিজের মতো পড়তে পারো।")
        if cmd == "/resume":
            self.preferences.resume()
            return self._ui("Rest, snooze and pause cleared. Your topic and notification preference are unchanged.", "বিশ্রাম, সাময়িক বিরতি ও রিমাইন্ডার বন্ধ রাখার সেটিং সরানো হয়েছে। টপিক ও নোটিফিকেশন পছন্দ বদলায়নি।")
        if cmd == "/rest":
            self.preferences.rest(self.now())
            return self._ui("Rest day set. No reminders today; nothing to catch up on.", "আজ বিশ্রাম। রিমাইন্ডার আসবে না, আর আজকের পড়া পুষিয়ে নেওয়ার চাপও নেই।")
        if cmd == "/snooze":
            until = self.preferences.snooze(self.now(), arg or "2h")
            return self._ui(f"Reminders snoozed until {until:%d %b %H:%M} Asia/Dhaka. Your topic stays the same.", f"রিমাইন্ডার {until:%d %b %H:%M} (ঢাকা সময়) পর্যন্ত বন্ধ থাকবে। টপিক বদলায়নি।")
        if cmd == "/defer":
            lesson = e.defer_current()
            return self._ui(f"Set aside {lesson['title']}. Use /return when you'd like to pick it back up.", f"পরে পড়ার জন্য রাখা হলো: {lesson['title']}। আবার শুরু করতে /return লিখো।") + "\n\n" + topic_report(self.coach, lesson["topic_id"], self.lang, compact=True)
        if cmd == "/return":
            if arg == "list":
                return self._ui("Set-aside topics (no deadlines)", "পরে পড়ার টপিক (ডেডলাইন নেই)") + "\n" + self._bullets(
                    f"{lesson['topic_id']} · {lesson['title']}" for lesson in e.deferred())
            lesson = e.resume_topic(arg or None)
            if not lesson:
                return self._ui("No topic is active. Use /today to check.", "বর্তমানে কোনো টপিক চালু নেই। দেখতে /today লিখো।")
            note = navigation_note(self.coach, current, lesson, self.lang)
            return self._ui(f"Active topic: {lesson['title']}.", f"বর্তমান টপিক: {lesson['title']}।") + ("\n\n" + note if note else "")
        if cmd == "/tracking":
            if arg == "reset":
                self.coach.reset_baseline()
                return self._ui("Baseline reset requested. Existing evidence remains; intervening commits will not be imported.", "নতুন baseline-এর অনুরোধ সেভ হয়েছে; আগের evidence থাকবে, মাঝের commit যাচাই হবে না।")
            if arg == "check":
                self.coach.scan(now=self.now())
            elif arg:
                return self._ui("Use /tracking, /tracking check or /tracking reset.", "/tracking, /tracking check বা /tracking reset লিখো।")
            result = tracking_status(self.coach, self.lang)
            pending, _ = event_report(self.coach, self.coach.pending_events(), self.lang)
            if pending:
                result += "\n\n" + pending
            return result + ("\n\n" + topic_report(self.coach, current["topic_id"], self.lang, compact=True) if current else "")
        if cmd == "/checklist":
            tid = arg or (current["topic_id"] if current else "")
            if tid not in self.coach.lessons:
                return self._ui("Use /checklist TOPIC_ID.", "/checklist TOPIC_ID লিখো।")
            return topic_report(self.coach, tid, self.lang)
        if cmd == "/roadmap":
            return self._ui("Curriculum", "কারিকুলাম") + "\n" + "\n".join(f"• {m.replace('-', ' ').title()}: {len(rows)}" for m, rows in self.modules)
        if cmd == "/progress":
            data = e.status()
            if self.lang == "bn":
                rows = [f"{PAIRS_BN[key]}: {self._mode(value) if key == 'mode' else ('হ্যাঁ' if value else 'না') if key == 'paused' else value}"
                        for key, value in data.items() if key in PAIRS_BN]
                rows.append(f"বর্তমান টপিক: {current['topic_id']} · {current['title']}" if current else
                            "পরে রাখা টপিক ধরতে /return লিখো।" if e.deferred() else "কারিকুলামের সব টপিক শেষ।")
                return "\n".join(rows) + "\n" + overview_text(self.coach, self.lang, self.now().astimezone(DHAKA).date())
            return plain_pairs({key: value for key, value in data.items() if key in {"mode", "paused", "total", "completed"}}) + (
                f"\nCurrent: {current['topic_id']} · {current['title']}" if current else ("\nNo active topic. Use /return to pick up a topic you set aside."
                                 if e.deferred() else "\nAll curriculum topics completed.")) + "\n" + overview_text(self.coach, self.lang, self.now().astimezone(DHAKA).date())
        if cmd == "/report":
            r = e.weekly()
            if self.lang == "bn":
                return self._report_bn(r, current) + "\n" + overview_text(self.coach, self.lang, self.now().astimezone(DHAKA).date())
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
            return "\n".join([*lines, r["priority"], overview_text(self.coach, self.lang, self.now().astimezone(DHAKA).date())])
        if cmd == "/revision":
            due = e.due()
            if self.lang == "bn" and due:
                return ("ঐচ্ছিক রিভিশন · সর্বোচ্চ তিনটি টপিক\n" +
                        "\n".join(f"• {row['topic_id']} {row['title']}" for row in due) +
                        "\n/revisit TOPIC দিয়ে লেসন খোলো। একটি ধারণা মনে করো, একটি কোডিং অনুশীলন আবার করো, "
                        "আর সোর্সের সঙ্গে নিজের ব্যাখ্যা মেলাও। ফল সেভ করো: /revise TOPIC pass বা /revise TOPIC retry।")
            return ("Optional revision · up to three topics\n" + "\n".join(
                f"• {row['topic_id']} {row['title']}" for row in due) +
                "\nOpen a due lesson with /revisit TOPIC. Recall one concept, redo a coding challenge, "
                "and compare your explanation with the source. Save with /revise TOPIC pass or retry.") if due else self._ui("No revision is due.", "এখন কোনো রিভিশন বাকি নেই।")
        if cmd == "/postpone":
            parts = arg.split()
            if len(parts) not in (1, 2) or (len(parts) == 2 and not parts[1].isdecimal()):
                return self._ui("Use /postpone TOPIC [DAYS].", "/postpone TOPIC [DAYS] লিখো।")
            date = e.postpone_revision(parts[0], int(parts[1]) if len(parts) == 2 else 7)
            return self._ui(f"Revision set aside until {date}.", f"রিভিশন {date} পর্যন্ত পিছিয়ে দেওয়া হয়েছে।")
        if cmd == "/revise":
            parts = arg.split()
            if len(parts) != 2 or parts[1] not in {"pass", "retry"}:
                return self._ui("Use /revise TOPIC pass or /revise TOPIC retry.", "/revise TOPIC pass বা /revise TOPIC retry লিখো।")
            due = e.revision(parts[0], parts[1] == "pass")
            return self._ui(f"Revision saved. Next due: {due}.", f"রিভিশন সেভ হয়েছে। পরের তারিখ: {due}।") if due else self._ui("Revision saved. Planned review series complete.", "রিভিশন সেভ হয়েছে। নির্ধারিত রিভিশনগুলো শেষ।")
        if cmd == "/calendar":
            return self._ui("Calendar study blocks are optional and silent by default. This command doesn't create or move events.",
                            "ক্যালেন্ডারে পড়ার সময় রাখা ঐচ্ছিক। ডিফল্টভাবে কোনো নোটিফিকেশন নেই। এই কমান্ড ইভেন্ট তৈরি বা সরায় না।")
        if cmd == "/revisit":
            lesson = next((row for _, rows in self.modules for row in rows if row["topic_id"] == arg), None)
            return format_lesson(lesson, e.mode(), lesson_url(arg, self.ref), lang=self.lang) if lesson else self._ui("Use /revisit TOPIC with a valid topic ID.", "/revisit TOPIC লিখে সঠিক টপিক আইডি দাও।")
        if not current:
            return (self._ui("No active topic. Use /return to pick up a topic you set aside.", "বর্তমানে কোনো টপিক চালু নেই। পরে রাখা টপিক ধরতে /return লিখো।")
                    if e.deferred() else self._ui("All topics are complete. Use /revision or /revisit TOPIC to review.", "সব টপিক শেষ। ঝালিয়ে নিতে /revision বা /revisit TOPIC লিখো।"))
        tid = current["topic_id"]
        url = lesson_url(tid, self.ref)
        res = current["resources"]
        if cmd == "/today":
            prefix = self._ui("Review of a completed topic\n\n", "সম্পন্ন টপিকের রিভিশন\n\n") if e.is_completed(tid) else ""
            return prefix + format_lesson(current, e.mode(), url, lang=self.lang)
        if cmd == "/github":
            return url
        if cmd == "/resources":
            blocks = [self._ui("Try /practice first. Video is optional; skip it if you understand and can code the concept.",
                               "আগে /practice করো। ভিডিও ঐচ্ছিক; ধারণাটি বুঝে কোড করতে পারলে বাদ দাও।")]
            for label, entries in (
                (self._ui("Readings and documentation", "পড়ার উপকরণ ও documentation"), res["readings"]),
                (self._ui("Primary video (optional)", "মূল ভিডিও (ঐচ্ছিক)"), [res["primary_video"]]),
                (self._ui("Optional alternatives", "ঐচ্ছিক বিকল্প ভিডিও"), res["alternative_videos"]),
                (self._ui("Optional practice exercises", "ঐচ্ছিক অতিরিক্ত অনুশীলন"), res.get("practice_exercises", [])),
            ):
                if entries:
                    blocks.append(label + "\n" + self._bullets(
                        format_video(r, self.lang) if "creator" in r else f"{r['title']}: {r['url']}"
                        for r in entries))
            return "\n\n".join(blocks)
        if cmd == "/dataset":
            return self._bullets(f"{r['title']}: {r.get('url') or r.get('instructions')}" for r in res["datasets"])
        if cmd == "/practice":
            blocks = [self._ui("Implementation", "কোডিং অনুশীলন") + "\n" +
                      self._bullets(current["practice"]["tasks"]),
                      self._ui("Acceptance criteria", "কাজ যাচাইয়ের শর্ত") + "\n" +
                      self._bullets(current["practice"]["acceptance_criteria"])]
            if res.get("practice_exercises"):
                blocks.append(self._ui("Optional practice exercises", "ঐচ্ছিক অতিরিক্ত অনুশীলন") + "\n" +
                              self._bullets(f"{r['title']}: {r['url']}" for r in res["practice_exercises"]))
            blocks.append(self._ui("Try independently before opening /resources. Watching videos is not required.",
                                   "নিজে চেষ্টা করে তারপর /resources দেখো। ভিডিও দেখা বাধ্যতামূলক নয়।"))
            return "\n\n".join(blocks)
        if cmd == "/interview":
            return self._bullets(current["assessment"]["interview"])
        if cmd == "/quiz":
            choice = arg.casefold()
            if choice == "pause":
                self.quiz_reply_context = None
                return self._ui("Quiz paused. Your answers are saved. Use /quiz to resume.",
                                "কুইজে বিরতি দেওয়া হয়েছে। আগের উত্তর সেভ আছে। /quiz লিখে আবার শুরু করো।")
            if choice not in {"", "reset"}:
                return self._ui("Use /quiz, /quiz pause or /quiz reset.", "/quiz, /quiz pause বা /quiz reset লিখো।")
            self._load_quiz(current, start=True, reset=choice == "reset")
            return self._show_quiz_item()
        if cmd in {"/hint", "/answer"}:
            if not self._load_quiz(current):
                return self._ui("Start the current lesson assessment with /quiz.", "বর্তমান লেসনের কুইজ শুরু করতে /quiz লিখো।")
            if self.quiz_index >= len(self.quiz):
                return self._show_quiz_item()
            q = self.quiz[self.quiz_index]
            if cmd == "/hint":
                return hint(q, lang=self.lang) + "\n\n" + self._show_quiz_item()
            result = grade(q, arg)
            if not result.submitted:
                return self._ui("No valid answer recorded. Enter an option or your own answer.",
                                "উত্তর সেভ হয়নি। অপশন বেছে নাও বা নিজের উত্তর লিখো।") + "\n\n" + self._show_quiz_item()
            # Raw free text is never stored; only objective selections are retained for scoring.
            if result.correct is not None:
                self.responses[str(self.quiz_index + 1)] = result.selected
            self.quiz_index += 1
            self.preferences.save_quiz(current, self.quiz_index, self.responses)
            verdict = self._ui("Correct. ", "সঠিক। ") if result.correct is True else self._ui("Incorrect. ", "ভুল। ") if result.correct is False else self._ui("Self-assessed. ", "নিজে যাচাই করো। ")
            explanation = result.explanation or self._ui("No automatic score.", "স্বয়ংক্রিয় স্কোর নেই।")
            if self.lang == "bn":
                explanation = result.explanation_bn or (
                    "বাংলা ব্যাখ্যা নেই। ইংরেজি ব্যাখ্যা: " + result.explanation
                    if result.explanation else explanation)
            return verdict + explanation + "\n\n" + self._show_quiz_item()
        if cmd == "/practiced":
            e.confirm_practice(arg or None)
            return self._ui("Practice confirmed by you.", "অনুশীলন শেষ বলে নিশ্চিত করেছ।") + "\n" + topic_report(self.coach, tid, self.lang, compact=True)
        if cmd == "/assessed":
            if arg.lower() != "yes" or not self._load_quiz(current) or self.quiz_index != len(self.quiz or ()):
                return self._ui("Finish /quiz and review your work, then use /assessed yes.", "/quiz শেষ করে কাজ যাচাই করো, তারপর /assessed yes লিখো।")
            try:
                e.confirm_assessment(self.responses)
            except ValueError as exc:
                return self._ui(f"{exc} Use /quiz reset for another attempt.", f"{error_bn(str(exc))} আবার চেষ্টা করতে /quiz reset লিখো।")
            return self._ui("Assessment recorded. /next checks the completion requirements.", "যাচাই সেভ হয়েছে। /next দিলে টপিক শেষ করার শর্তগুলো দেখা হবে।") + "\n" + topic_report(self.coach, tid, self.lang, compact=True)
        if cmd in {"/done", "/next"}:
            finished = e.complete()
            self.preferences.clear_quiz(finished)
            self.quiz = None
            self.quiz_topic = None
            self.quiz_reply_context = None
            self.responses = {}
            nxt = e.current()
            message = self._ui(f"Completed {finished['title']}. ", f"শেষ করেছ: {finished['title']}। ") + (self._ui(f"Next: {nxt['title']}.", f"পরের টপিক: {nxt['title']}।") if nxt else (self._ui("No active topic. Use /return to pick up a topic you set aside.", "বর্তমানে কোনো টপিক চালু নেই। পরে রাখা টপিক ধরতে /return লিখো।")
                                                                     if e.deferred() else self._ui("All topics complete.", "সব টপিক শেষ।")))
            related = related_text(self.coach, finished["topic_id"], self.lang)
            return message + ("\n" + related if related else "") + self._ui("\nOptional review: /revision.", "\nঝালিয়ে নিতে /revision।")
        return self._ui("Unknown command. Use /help.", "কমান্ডটি চেনা যায়নি। /help লিখো।")
