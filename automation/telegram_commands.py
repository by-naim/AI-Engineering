"""The shared /help and Telegram command-menu catalog."""

from automation.telegram_delivery import TelegramError

# Keep command names invariant. Arguments shown in help are not command names.
_COMMANDS = (
    ("start", "", "সহকারী চালু করুন; আগের অগ্রগতি থাকবে", "Start without resetting progress"),
    ("help", "", "সব কমান্ড দেখুন", "Show all commands"),
    ("today", "", "বর্তমান lesson দেখুন", "Show the current lesson"),
    ("next", "", "Practice ও assessment শেষ হলে পরের topic নিন", "Advance after practice and assessment"),
    ("done", "", "বর্তমান topic শেষ করে এগিয়ে যান", "Complete the current topic and advance"),
    ("defer", "", "বর্তমান topic পরে পড়ার জন্য রাখুন", "Set the current topic aside"),
    ("return", "[list|TOPIC]", "পরে রাখা topic দেখুন বা আবার শুরু করুন", "List or resume a set-aside topic"),
    ("revisit", "TOPIC", "বর্তমান topic না বদলে অন্য lesson দেখুন", "Open another lesson without changing your active topic"),
    ("topics", "[MODULE]", "মডিউল বা নির্দিষ্ট মডিউলের টপিক ও অগ্রগতি দেখুন", "List modules or topics with completion status"),
    ("search", "KEYWORD", "কীওয়ার্ড দিয়ে কারিকুলামের টপিক খুঁজুন", "Search curriculum topics by keyword"),
    ("goto", "TOPIC_ID", "অগ্রগতি না বদলে নির্বাচিত টপিক খুলুন", "Switch directly to a topic without completing skipped work"),
    ("back", "", "আগের চালু টপিকে ফিরে যান", "Return to your previous active topic"),
    ("heatmap", "[log [TOPIC]]", "নিজের শেখার heatmap দেখুন বা পড়া নথিভুক্ত করুন", "View activity or record study privately"),
    ("roadmap", "", "সব module-এর তালিকা দেখুন", "View the curriculum modules"),
    ("progress", "", "আপনার শেখার অগ্রগতি দেখুন", "View your learning progress"),
    ("report", "", "সাপ্তাহিক অগ্রগতি দেখুন", "View your weekly report"),
    ("resources", "", "বর্তমান topic-এর video ও reading দেখুন", "View videos and readings for the current topic"),
    ("tracking", "[check|reset]", "GitHub practice tracker দেখুন বা নতুন check করুন", "View or check GitHub practice evidence"),
    ("checklist", "[TOPIC_ID]", "টপিকের minimum practice ও পরের ধাপ দেখুন", "View minimum practice and next steps"),
    ("github", "", "GitHub-এ lesson খুলুন", "Open the lesson on GitHub"),
    ("dataset", "", "Practice-এর dataset বা data তৈরির নিয়ম দেখুন", "View practice data or data-generation instructions"),
    ("practice", "", "Practice task ও জমা দেওয়ার শর্ত দেখুন", "View practical tasks and acceptance criteria"),
    ("interview", "", "Interview questions দেখুন", "View interview questions"),
    ("quiz", "[pause|reset]", "Quiz শুরু বা চালিয়ে যান; সরাসরি উত্তর দিতে পারবেন", "Start or resume the quiz; reply directly"),
    ("hint", "", "Quiz-এর জন্য ইঙ্গিত নিন", "Get a quiz hint"),
    ("answer", "ANSWER", "Quiz-এর উত্তর দিন (সরাসরি উত্তরও চলবে)", "Submit an answer (plain replies also work)"),
    ("practiced", "[COMMIT_URL]", "Practice শেষ হয়েছে বলে নথিভুক্ত করুন", "Record completed practice"),
    ("assessed", "yes", "Assessment শেষ হয়েছে বলে নথিভুক্ত করুন", "Record a completed assessment"),
    ("revision", "", "ঐচ্ছিক revision-এর তালিকা দেখুন", "List optional revisions"),
    ("postpone", "TOPIC [DAYS]", "Revision পরে করার জন্য রাখুন", "Postpone a revision"),
    ("revise", "TOPIC pass|retry", "Revision-এর ফল নথিভুক্ত করুন", "Record a revision result"),
    ("mode", "[quick|standard|deep]", "পড়ার ধরন দেখুন বা বদলান", "View or change your study mode"),
    ("settings", "[OPTION]", "Reminder ও পড়ার পছন্দ দেখুন বা বদলান", "View or change reminder and study preferences"),
    ("rest", "", "আজকের reminder বন্ধ রাখুন", "Turn off reminders for today"),
    ("snooze", "[DURATION]", "কিছু সময়ের জন্য reminder বন্ধ রাখুন", "Temporarily snooze reminders"),
    ("pause", "", "Reminder বন্ধ রাখুন; পড়া চালিয়ে যেতে পারবেন", "Pause reminders without pausing study"),
    ("resume", "", "Reminder-এর বিরতি তুলে নিন", "Clear reminder suppression"),
    ("calendar", "", "ঐচ্ছিক Calendar study block-এর নিয়ম দেখুন", "View optional Calendar study-block guidance"),
    ("language", "bn|en", "সহকারীর ভাষা বাংলা বা ইংরেজি করুন", "Switch the assistant to Bengali or English"),
)


def command_list(language="bn"):
    """Return fresh Telegram BotCommand objects; no network access."""
    return [
        {"command": command, "description": en if language == "en" else bn}
        for command, _, bn, en in _COMMANDS
    ]


def help_text(language="bn"):
    """Render the same catalog with localized help and literal English syntax."""
    is_en = language == "en"
    lines = ["Commands" if is_en else "কমান্ডের তালিকা"]
    for command, usage, bn, en in _COMMANDS:
        syntax = " ".join(filter(None, (f"/{command}", usage)))
        lines.append(f"{syntax} — {en if is_en else bn}")
    return "\n".join(lines)


def register_commands(client):
    """Publish the default/Bengali/English menus on explicit invocation only.

    The Telegram client locale selects a menu; the bot's stored language
    preference independently selects the in-chat interface language.
    """
    registered = []
    for locale, language in (("default", "bn"), ("bn", "bn"), ("en", "en")):
        payload = {"commands": command_list(language)}
        if locale != "default":
            payload["language_code"] = locale
        if client._call("setMyCommands", payload) is not True:
            raise TelegramError(f"Telegram did not confirm command registration for {locale}")
        registered.append(locale)
    return tuple(registered)
