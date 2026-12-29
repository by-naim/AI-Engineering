"""Telegram Bot API and resumable, conservative per-day lesson delivery."""
import hashlib
import json
import sqlite3
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class TelegramError(RuntimeError):
    """A Telegram error safe to show in logs (never includes URLs or secrets)."""


class Rejected(TelegramError):
    """Telegram explicitly rejected this request without accepting it."""


class AmbiguousDelivery(TelegramError):
    """The server may have received the request; never automatically repeat it."""


def _transport(url, payload, timeout):
    request = Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, json.load(response)
    except HTTPError as response:
        with response:
            try:
                return response.code, json.load(response)
            except (ValueError, OSError):
                return response.code, {}


class Telegram:
    def __init__(self, token, transport=None, sleep=time.sleep, max_retries=2, max_retry_after=30):
        if not token or any(c not in "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ:_-" for c in token):
            raise ValueError("Missing or invalid Telegram bot token")
        self._token = token
        self._transport = transport or _transport
        self._sleep = sleep
        self._max_retries = max_retries
        self._max_retry_after = max_retry_after

    def _call(self, method, payload, timeout=15):
        url = "https://api.telegram.org/bot" + self._token + "/" + method
        for attempt in range(self._max_retries + 1):
            try:
                status, body = self._transport(url, payload, timeout)
            except Exception:
                raise AmbiguousDelivery("Telegram request failed; server outcome is unknown") from None
            if not isinstance(body, dict):
                raise AmbiguousDelivery("Telegram returned an invalid response")
            if status == 429 or body.get("error_code") == 429:
                parameters = body.get("parameters")
                wait = parameters.get("retry_after", 1) if isinstance(parameters, dict) else 1
                if attempt == self._max_retries or type(wait) is not int or not 0 <= wait <= self._max_retry_after:
                    raise Rejected("Telegram rate limit; try again later")
                self._sleep(wait)
                continue
            if status == 200 and body.get("ok") is True and "result" in body:
                return body["result"]
            if 400 <= status < 500 and body.get("ok") is False:
                raise Rejected(f"Telegram rejected the request (HTTP {status})")
            raise AmbiguousDelivery("Telegram did not confirm whether the request succeeded")

    def send(self, chat_id, text):
        result = self._call("sendMessage", {"chat_id": chat_id, "text": text, "link_preview_options": {"is_disabled": True}})
        if not isinstance(result, dict) or type(result.get("message_id")) is not int:
            raise AmbiguousDelivery("Telegram did not return a message ID")
        return result["message_id"]

    def updates(self, offset=None, timeout=0):
        payload = {"timeout": timeout}
        if offset is not None:
            payload["offset"] = offset
        result = self._call("getUpdates", payload, timeout=max(15, timeout + 5))
        if not isinstance(result, list):
            raise TelegramError("Telegram did not return an update list")
        return result


def split_text(text, limit=4096):
    """Split plain text by UTF-16 code units, preserving full code points and order."""
    if limit < 2:
        raise ValueError("Message limit must be at least two UTF-16 code units")
    parts = []
    start = 0
    while start < len(text):
        end = start
        size = 0
        line_end = None
        while end < len(text):
            width = 2 if ord(text[end]) > 0xFFFF else 1
            if size + width > limit:
                break
            size += width
            end += 1
            if text[end - 1] == "\n" and size > limit * 0.65:
                line_end = end
        if end < len(text) and line_end is not None:
            end = line_end
        parts.append(text[start:end])
        start = end
    return parts


_LESSON_BN = {
    "AI ENGINEERING — TODAY'S LEARNING": "AI Engineering: আজকের পড়া",
    "Module": "মডিউল",
    "min": "মিনিট",
    "Start with active recall and the coding challenge. Video optional: skip it if you can explain and implement the idea. Use the primary video or documentation only for gaps.":
        "আগে নোট ছাড়া ধারণাটি মনে করো ও Coding Challenge করো। ভিডিও দেখা ঐচ্ছিক: বুঝিয়ে বলতে ও implement করতে পারলে বাদ দাও। আটকে গেলে মূল ভিডিও বা documentation দেখো।",
    "Optional practice exercises": "ঐচ্ছিক অতিরিক্ত অনুশীলন",
    "Explain the reasoning, then compare an experiment and analyze a failure.":
        "কেন এমন হলো বুঝিয়ে বলো। তারপর একটি experiment-এর ফল তুলনা করো এবং কোথায় কাজ করেনি দেখো।",
    "runtime unconfirmed": "ভিডিওর সময়কাল যাচাই করা হয়নি",
    "Objectives": "যা শিখবে",
    "Primary video": "মূল ভিডিও",
    "No primary video assigned.": "মূল ভিডিও দেওয়া হয়নি।",
    "Optional videos": "ঐচ্ছিক ভিডিও",
    "Readings": "পড়ার উপকরণ",
    "Practice data": "অনুশীলনের Dataset",
    "Practical tasks": "হাতে-কলমে অনুশীলন",
    "Acceptance criteria": "কাজটি ঠিক হয়েছে কি না যাচাই করো",
    "Concept questions": "ধারণা যাচাইয়ের প্রশ্ন",
    "Interview practice": "Interview অনুশীলন",
    "Coding challenge": "Coding Challenge",
    "Lesson page": "পুরো Lesson-এর লিংক",
    "None listed.": "কিছু দেওয়া হয়নি।",
}


def midday_followup(lesson, lang="en"):
    """A small invitation to practice, never a new required task."""
    title = lesson["title"]
    if lang == "bn":
        return (f"আজ দুপুরে সময় পেলে {title} নিয়ে ১০ মিনিট নিজের মতো code করার চেষ্টা করো। "
                "পুরো solution না নিয়ে আটকে গেলে AI-এর কাছে ছোট hint চাও, তারপর নিজে run করে দেখো। "
                "আজ সময় না হলে সমস্যা নেই।")
    return (f"If you have ten minutes, try a small piece of {title} code yourself. "
            "If stuck, ask AI for a hint rather than a full solution, then run and check your work. "
            "No pressure if not.")


def evening_followup(lesson, lang="en", weekday=0):
    """Rotate recall, debugging and interview prompts deterministically by weekday."""
    title = lesson["title"]
    if lang == "bn":
        prompts = (
            f"আজ সময় পেলে {title} থেকে কী শিখেছ, নোট না দেখে একবার মনে করো।",
            f"{title} নিয়ে ৫ মিনিট ভাবো: নতুন dataset হলে code-এর কোন অংশ বদলাতে হবে?",
            f"{title} নিয়ে আজ coding করে থাকলে একটি error বা অপ্রত্যাশিত ফলের কারণ নিজের ভাষায় বুঝিয়ে বলো।",
            f"Interview practice: {title} কী কাজে লাগে এবং কখন ব্যবহার না করাই ভালো? নিজের ভাষায় বলার চেষ্টা করো।",
            f"{title} নিয়ে ছোট একটি experiment করে থাকলে ভাবো: ফলটি বিশ্বাস করার মতো কি না, কীভাবে যাচাই করবে?",
            f"{title} বুঝতে AI-এর সাহায্য নিয়ে থাকলে নোট না দেখে একটি ছোট অংশ নিজে implement করার চেষ্টা করো।",
            f"{title} নিয়ে কোথায় আটকে আছ ভাবো। চাইলে /today বা /revision দিয়ে পরে আবার ধরতে পারো।",
        )
        return prompts[weekday % len(prompts)] + " সময় না হলে সমস্যা নেই।"
    prompts = (
        f"If you have time today, recall one thing you learned from {title} without looking at your notes.",
        f"For {title}, what would you change in your code if you used a different dataset?",
        f"If you tried {title} today, explain one error or unexpected result in your own words.",
        f"Interview practice: explain one use and one limitation of {title}.",
        f"If you ran a {title} experiment, how would you check whether the result is reliable?",
        f"If AI helped you with {title}, try reproducing one small part without looking at the solution.",
        f"Think about one remaining gap in {title}. Use /today or /revision when ready.",
    )
    return prompts[weekday % len(prompts)] + " No pressure if not."


def format_video(item, lang="en"):
    """Describe the selected video scope and duration in a plain-text message."""
    details = list(item.get("sections", [])) + [str(item[k]) for k in ("segment", "chapter", "coverage_note") if item.get(k)]
    seconds = item.get("duration_seconds")
    unconfirmed = _LESSON_BN["runtime unconfirmed"] if lang == "bn" else "runtime unconfirmed"
    runtime = unconfirmed if seconds is None else f"{seconds // 60}:{seconds % 60:02d}"
    result = f"{item['title']} ({item['creator']}; {runtime})\n{item['url']}"
    return result + ("\n" + "\n".join(details) if details else "")


def format_lesson(lesson, mode, url, lang="en"):
    """Create a readable plain-text lesson without Telegram markup escaping."""
    if mode not in ("quick", "standard", "deep"):
        raise ValueError("অজানা Lesson মোড।" if lang == "bn" else "Unknown lesson mode")
    module = lesson["topic_id"].rsplit("-", 1)[0].replace("-", " ").title()
    t = (lambda label: _LESSON_BN.get(label, label)) if lang == "bn" else (lambda label: label)
    blocks = [f"AI ENGINEERING — TODAY'S LEARNING\nModule: {module}\n{lesson['title']}\n"
              f"{lesson['topic_id']} • {mode.title()} mode • {lesson['estimated_minutes'][mode]} min"]
    if lang == "bn":
        blocks = [f"{t("AI ENGINEERING — TODAY'S LEARNING")}\n{t('Module')}: {module}\n{lesson['title']}\n"
                  f"{lesson['topic_id']} • {mode.title()} মোড • {lesson['estimated_minutes'][mode]} {t('min')}"]
    blocks.append(t("Start with active recall and the coding challenge. Video optional: skip it if you can explain and implement the idea. Use the primary video or documentation only for gaps."))
    if mode == "deep":
        blocks.append(t("Explain the reasoning, then compare an experiment and analyze a failure."))
    resources = lesson["resources"]
    def section(label, entries, empty="None listed."):
        blocks.append(t(label) + "\n" + ("\n".join(f"• {entry}" for entry in entries) if entries else t(empty)))
    def linked(item):
        return item["title"] + (f": {item['url']}" if item.get("url") else "")
    section("Objectives", lesson["objectives"])
    practice = lesson["practice"]
    assessment = lesson["assessment"]
    section("Concept questions", assessment["concept"])
    section("Practical tasks", practice["tasks"])
    section("Coding challenge", assessment["coding"])
    section("Practice data", [linked(item) + (f"\n{item['instructions']}" if item.get("instructions") else "")
                              for item in resources.get("datasets", [])])
    if resources.get("practice_exercises"):
        section("Optional practice exercises", [linked(item) for item in resources["practice_exercises"]])
    if practice.get("acceptance_criteria"):
        section("Acceptance criteria", practice["acceptance_criteria"])
    section("Interview practice", assessment["interview"])
    section("Readings", [linked(item) for item in resources.get("readings", [])])
    primary = resources.get("primary_video")
    section("Primary video", [format_video(primary, lang)] if primary else [], "No primary video assigned.")
    if resources.get("alternative_videos"):
        section("Optional videos", [format_video(item, lang) for item in resources["alternative_videos"]])
    blocks.append(t("Lesson page") + "\n" + url)
    return "\n\n".join(blocks)


def deliver(client, chat_id, db, local_date, topic_ids, text):
    """Deliver once per chat/local day; SQLite reserves each part before any send."""
    own = not isinstance(db, sqlite3.Connection)
    conn = sqlite3.connect(db) if own else db
    try:
        return _deliver(client, str(chat_id), conn, str(local_date), tuple(topic_ids), text)
    finally:
        if own:
            conn.close()


def _deliver(client, chat_id, conn, day, topic_ids, text):
    parts = split_text(text)
    if not parts:
        raise ValueError("Cannot deliver an empty lesson")
    digest = hashlib.sha256(json.dumps([topic_ids, parts], ensure_ascii=False).encode()).hexdigest()
    with conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS telegram_day (
            chat_id TEXT NOT NULL, day TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY (chat_id, day))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS telegram_part (
            chat_id TEXT NOT NULL, day TEXT NOT NULL, part INTEGER NOT NULL,
            state TEXT NOT NULL, message_id INTEGER,
            PRIMARY KEY (chat_id, day, part))""")
        conn.execute("INSERT OR IGNORE INTO telegram_day VALUES (?,?,?)", (chat_id, day, digest))
        existing = conn.execute("SELECT digest FROM telegram_day WHERE chat_id=? AND day=?", (chat_id, day)).fetchone()[0]
    if existing != digest:
        return {"status": "conflict", "message_ids": [], "parts": len(parts)}
    sent = []
    for ordinal, part in enumerate(parts):
        key = (chat_id, day, ordinal)
        with conn:
            reserved = conn.execute("INSERT OR IGNORE INTO telegram_part VALUES (?,?,?,'reserved',NULL)", key).rowcount
            record = conn.execute("SELECT state,message_id FROM telegram_part WHERE chat_id=? AND day=? AND part=?", key).fetchone()
        if not reserved:
            if record[0] != "sent":
                return {"status": "uncertain", "message_ids": sent, "parts": len(parts)}
            sent.append(record[1])
            continue
        try:
            message_id = client.send(chat_id, part)
        except Rejected:
            with conn:
                conn.execute("DELETE FROM telegram_part WHERE chat_id=? AND day=? AND part=?", key)
            return {"status": "rejected", "message_ids": sent, "parts": len(parts)}
        except AmbiguousDelivery:
            # A committed reservation survives process crashes and unknown network outcomes.
            return {"status": "uncertain", "message_ids": sent, "parts": len(parts)}
        with conn:
            conn.execute("UPDATE telegram_part SET state='sent', message_id=? WHERE chat_id=? AND day=? AND part=?",
                         (message_id, *key))
        sent.append(message_id)
    return {"status": "delivered", "message_ids": sent, "parts": len(parts)}
