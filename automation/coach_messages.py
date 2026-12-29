"""Short Bengali/English topic coach summaries and scheduled private messages."""
from automation.notifications import DHAKA
from automation.telegram_delivery import deliver

HOURS = (12, 17, 21)
MAX_PUSH_REPORTS = 3

def words(lang, bn, en):
    return bn if lang == "bn" else en


def related_text(coach, tid, lang):
    rows = coach.related(tid)
    if not rows:
        return ""
    label = words(lang, "সম্পর্কিত টপিক (ঐচ্ছিক, বাধ্যতামূলক নয়):", "Related topics (optional, not prerequisites):")
    names = ", ".join(x["title"] + " (" + x["topic_id"] + " · " +
                      (words(lang, "সম্পন্ন", "completed") if coach.progress(x["topic_id"])[2] else words(lang, "বাকি", "not completed")) + ")" for x in rows)
    return label + " " + names


def topic_report(coach, tid, lang, *, compact=False):
    lesson = coach.lessons[tid]
    ev = coach.evidence(tid)
    practice, assessment, complete = coach.progress(tid)
    lines = [f"{lesson['title']} · {tid}"]
    if ev["files"]:
        parsed = sum(row[3] in ("parsed", "partial") for row in ev["files"])
        lines.append(words(lang,
                           f"GitHub-এ পাওয়া practice file: {len(ev['files'])} ({parsed}টিতে Python code পড়া গেছে)।",
                           f"Observed GitHub practice files: {len(ev['files'])} ({parsed} with parseable Python code)."))
        if parsed < len(ev["files"]) or any(row[3] == "partial" for row in ev["files"]):
            lines.append(words(lang, "কিছু source পুরোপুরি পড়া যায়নি; তাই analysis আংশিক।", "Some source was not fully parseable; evidence is partial."))
        present = [bn if lang == "bn" else en for en, bn, seen in ev["coverage"] if seen]
        missing = [bn if lang == "bn" else en for en, bn, seen in ev["coverage"] if not seen]
        if present:
            lines.append(words(lang, "কোডে যে ইঙ্গিত পাওয়া গেছে: ", "Static code indicators: ") + "; ".join(present))
        if missing:
            lines.append(words(lang, "ন্যূনতম যা কোডে এখনো নিশ্চিতভাবে দেখা যায়নি: ", "Minimum indicators not yet observed: ") + "; ".join(missing))
        elif ev["coverage"]:
            lines.append(words(lang, "সব নির্ধারিত static code indicator পাওয়া গেছে; এখন নিজে run ও ফল যাচাই করো।", "All configured static code indicators were observed; run and verify the work yourself."))
        if not ev["coverage"]:
            lines.append(words(lang, "এই টপিকে নির্দিষ্ট static checklist নেই; lesson task-এর সঙ্গে নিজের code মিলিয়ে দেখো।", "No topic-specific static rubric; compare the code with the lesson task."))
        lines.append(words(lang, "শুধু code দেখে শেখা, সঠিক output বা mastery নিশ্চিত করা যায় না।", "Code inspection does not establish learning, execution results or mastery."))
    else:
        lines.append(words(lang, "নতুন শনাক্তযোগ্য GitHub practice এখনো পাওয়া যায়নি; এতে শেখোনি এমন প্রমাণ হয় না।", "No new mapped GitHub practice observed; this does not mean you have not studied."))
        missing = [bn if lang == "bn" else en for en, bn, seen in ev["coverage"] if not seen]
        if missing:
            lines.append(words(lang, "ন্যূনতম practice checklist: ", "Minimum practice checklist: ") + "; ".join(missing))
    if not compact or not ev["coverage"]:
        lines.append(words(lang, "মূল exercise: ", "Core exercise: ") + lesson["practice"]["tasks"][0])
        lines.append(words(lang, "কাজটি যাচাই: ", "Verify your work: ") + lesson["practice"]["acceptance_criteria"][0])
    if complete:
        lines.append(words(lang, "টপিকটি তোমার নিশ্চিত করা assessment ও practice অনুযায়ী সম্পন্ন। প্রয়োজনে /revision।",
                           "Completed through your confirmed practice and assessment. Review with /revision."))
    elif practice and assessment:
        lines.append(words(lang, "Practice ও assessment নিশ্চিত হয়েছে। এখন /next দিয়ে পরের টপিকে যাওয়ার জন্য প্রস্তুত।",
                           "Practice and assessment are confirmed. You're ready to use /next."))
    elif not practice and not assessment:
        lines.append(words(lang, "বাকি: কাজ নিজে run করে /practiced, তারপর /quiz ও /assessed yes।", "Remaining: run and check work, /practiced, then /quiz and /assessed yes."))
    elif not practice:
        lines.append(words(lang, "বাকি: code run ও যাচাই করে /practiced।", "Remaining: run and verify the code, then /practiced."))
    else:
        lines.append(words(lang, "বাকি: /quiz ও /assessed yes।", "Remaining: /quiz and /assessed yes."))
    related = related_text(coach, tid, lang)
    if related:
        lines.append(related)
    return "\n".join(lines)


def overview_text(coach, lang, today=None):
    summary = coach.overview(today)
    return words(lang,
                 f"GitHub evidence: {summary['topics']}টি টপিকে {summary['files']}টি শনাক্তযোগ্য practice file; গত ৭ দিনে {summary['commits_last7']}টি practice commit change দেখা হয়েছে। এগুলো completion নয়।",
                 f"GitHub evidence: {summary['files']} mapped practice files across {summary['topics']} topics; {summary['commits_last7']} practice commit changes observed in the last 7 days. Not completion.")

def tracking_status(coach, lang):
    cursor, status = coach.state()
    label = words(lang, "GitHub practice tracker", "GitHub practice tracker")
    explanation = {
        "not_started": words(lang,"প্রথম scheduled check-এ baseline তৈরি হবে।","First scheduled check will establish a baseline."),
        "baseline": words(lang,"Tracking baseline তৈরি হয়েছে; এখনকার পরের push গুলো দেখা হবে।","Tracking baseline set; future pushes will be inspected."),
        "current": words(lang,"নতুন শনাক্তযোগ্য practice file change নেই।","No newly mapped practice file change."),
        "reviewed": words(lang,"নতুন practice code-এর static evidence পড়া হয়েছে।","Static evidence of new practice code was reviewed."),
        "partial_history": words(lang,"নতুন commit বেশি; পরের check-এ বাকি history দেখা হবে।","More commits remain for a later check."),
        "unavailable": words(lang,"GitHub check করা যায়নি; আগের রেকর্ড সুরক্ষিত আছে।","GitHub could not be checked; previous records are preserved."),
        "history_gap": words(lang,"পুরোনো cursor সাম্প্রতিক ১০০ commit-এ নেই। /tracking reset নতুন baseline করবে; মাঝের commit যাচাই হবে না।","Cursor not in recent 100 commits. /tracking reset establishes a new baseline; intervening commits will not be reviewed."),
        "large_commit": words(lang,"বড় commit সীমার বাইরে; review অসম্পূর্ণ। /tracking reset দিলে সেই gap বাদ দিয়ে নতুন baseline শুরু হবে।","A large commit exceeded review limits. /tracking reset explicitly skips that gap and establishes a new baseline."),
    }.get(status,status)
    return f"{label}\nhttps://github.com/by-naim/AI-Engineering (main)\n{explanation}" + (f"\nCursor: {cursor[:8]}" if cursor else "")


def event_report(coach, events, lang):
    if not events:
        return "", []
    lines = [words(lang, "নতুন GitHub practice activity", "New GitHub practice activity")]
    topics = list(dict.fromkeys(topic for _, _, topic in events))
    # Cap summary size, but include event IDs only for topics summarized.
    selected = topics[:2]
    used = [event for event in events if event[2] in selected]
    for tid in selected:
        hashes = list(dict.fromkeys(sha for _, sha, topic in used if topic == tid))
        lines.append("")
        lines.append(" · ".join("https://github.com/by-naim/AI-Engineering/commit/" + sha for sha in hashes[-2:]))
        if tid == "unmapped":
            lines.append(words(lang, "Practice code পাওয়া গেছে, তবে নির্দিষ্ট topic শনাক্ত হয়নি। practice/MODULE/TOPIC_ID/ path ব্যবহার করলে mapping নির্ভুল হবে।",
                               "Practice code found, but no unambiguous topic. Use practice/MODULE/TOPIC_ID/ for reliable mapping."))
        else:
            lines.append(topic_report(coach, tid, lang, compact=True))
    return "\n".join(lines), [event[0] for event in used]


def navigation_note(coach, old, new, lang):
    if not old or (new and new["topic_id"] == old["topic_id"]) or coach.progress(old["topic_id"])[2]:
        return ""
    return words(lang, "আগের টপিকটি অসম্পূর্ণ অবস্থায় রাখা হয়েছে। ফেরার আগে দেখে নাও:", "Previous topic remains incomplete. Before you return, check:") + "\n" + topic_report(coach, old["topic_id"], lang, compact=True)


def reminder_base(coach, topic, hour, lang):
    if topic is None:
        return ""
    title = topic["title"]
    if hour == 12:
        return words(lang, f"{title} নিয়ে সময় পেলে ১০–১৫ মিনিট নিজে code করার চেষ্টা করো। পুরো AI solution নেওয়ার আগে ছোট hint নাও।",
                     f"If you have time, try 10–15 minutes of {title} coding yourself. Ask for a small AI hint before a full solution.")
    if hour == 17:
        return words(lang, f"{title} — আজকের minimum practice কোথায় দাঁড়িয়ে আছে, একবার দেখা যাক।",
                     f"{title} — let's check the minimum practice and evidence so far.")
    return words(lang, f"{title} — নোট না দেখে একটি concept নিজের ভাষায় বোঝাও। সময় না হলে সমস্যা নেই।",
                 f"{title} — explain one concept without notes. No pressure if not.")


def coach_enabled(prefs):
    rules = prefs.get()
    return rules["mode"] == "scheduled" and rules["local_time"] == "07:00" and prefs.coach_enabled()


def deliver_coach(client, chat, engine, prefs, coach, db, *, now, base=None):
    """One daily morning or three waking-hours follow-ups; persisted message snapshot."""
    local = now.astimezone(DHAKA)
    hour = local.hour
    if not coach_enabled(prefs) or prefs.blocked(local) or local.minute >= 30:
        return {"status": "skipped"}
    if hour not in HOURS and not (hour == 7 and base is not None):
        return {"status": "skipped"}
    # Use the existing morning ledger key; the evening legacy host hook is suppressed.
    slot = local.date().isoformat() if hour == 7 else f"{local.date().isoformat()}-coach-{hour:02}"
    saved = coach.get_slot(slot)
    if saved is None:
        status = coach.scan(now=local)
        # A pause command might have arrived in another process during the read.
        if prefs.blocked(local) or not coach_enabled(prefs):
            return {"status": "skipped"}
        lang = prefs.language()
        topic = engine.current()
        events = coach.pending_events()
        event_text, event_ids = event_report(coach, events, lang)
        parts = [base if hour == 7 else reminder_base(coach, topic, hour, lang)]
        if event_text:
            parts.append(event_text)
        if status in {"baseline", "unavailable", "history_gap", "large_commit", "partial_history"}:
            parts.append(tracking_status(coach, lang))
        if topic and hour in (17,21) and not any(event[2] == topic["topic_id"] for event in events):
            parts.append(topic_report(coach, topic["topic_id"], lang, compact=True))
        if hour == 21 and topic:
            prev = coach.previous_incomplete(topic["topic_id"]) if local.weekday() in (1, 4) else None
            if prev:
                parts.append(words(lang,"আগে অসম্পূর্ণ রেখে যাওয়া:", "Previous unfinished topic:") + "\n" + topic_report(coach, prev, lang, compact=True))
            due = engine.due()
            if due:
                parts.append(words(lang, "ঐচ্ছিক revision: ", "Optional reviews: ") + ", ".join(row["title"] for row in due[:2]))
        if not topic and not event_text and hour != 7:
            return {"status": "skipped"}
        text = "\n\n".join(part for part in parts if part)
        if not text:
            return {"status": "skipped"}
        saved = coach.save_slot(slot, text, [topic["topic_id"]] if topic else [], event_ids)
    body, topics, event_ids = saved
    if prefs.blocked(local) or not coach_enabled(prefs):
        return {"status": "skipped"}
    result = deliver(client, chat, db, slot, topics, body)
    if result["status"] in {"delivered", "uncertain"}:
        # If Telegram may have accepted the message, do not repeat its event in
        # a different slot. The evidence remains accessible via /checklist.
        coach.mark_reported(event_ids)
    return result


def watch_slot(now):
    """A 30-minute waking-hours check window, excluding scheduled lesson slots."""
    local = now.astimezone(DHAKA)
    if not 7 <= local.hour < 21:
        return None
    half = 0 if local.minute < 30 else 30
    if local.hour in (7,12,17) and half == 0:
        return None
    return f"{local.date().isoformat()}-watch-{local.hour:02}{half:02}"


def watch_coach(client, chat, engine, prefs, coach, db, *, now):
    """Notify only on actual newly observed practice code; idle polls are silent."""
    local = now.astimezone(DHAKA)
    slot = watch_slot(local)
    if slot is None or not coach_enabled(prefs) or prefs.blocked(local):
        return {"status": "skipped"}
    saved = coach.get_slot(slot)
    if saved is None:
        coach.scan(now=local)
        if prefs.blocked(local) or not coach_enabled(prefs):
            return {"status": "skipped"}
        events = coach.pending_events()
        # Cap standalone alerts; overflow stays queued for the next regular window.
        if not events or coach.watch_message_count(local.date().isoformat()) >= MAX_PUSH_REPORTS:
            coach.save_slot(slot, "", [], [])
            return {"status": "quiet"}
        body, event_ids = event_report(coach, events, prefs.language())
        topic_ids = list(dict.fromkeys(event[2] for event in events if event[0] in event_ids))
        saved = coach.save_slot(slot, body, topic_ids, event_ids)
    body, topics, event_ids = saved
    if not body:
        return {"status": "quiet"}
    if prefs.blocked(local) or not coach_enabled(prefs):
        return {"status": "skipped"}
    result = deliver(client, chat, db, slot, topics, body)
    if result["status"] in {"delivered", "uncertain"}:
        coach.mark_reported(event_ids)
    return result
