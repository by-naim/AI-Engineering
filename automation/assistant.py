"""Local learning assistant; preview commands never connect to Telegram."""
import argparse
import json
import os
import sqlite3
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

from automation.bot import Bot
from automation.coach_messages import HOURS, coach_enabled, deliver_coach, watch_coach, watch_slot
from automation.calendar_sync import CalendarHTTPError, CalendarSafetyError, sync_event
from automation.engine import Engine
from automation.lessons import lesson_url, load_modules
from automation.notifications import DHAKA, Preferences
from automation.telegram_commands import register_commands
from automation.telegram_delivery import Telegram, TelegramError, deliver, format_lesson, split_text

DEFAULT_DB = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "ai-engineering" / "progress.sqlite3"
DEFAULT_REF = "main"
# Updates expire after 24 h. Expire our old watermark before Telegram may
# restart its update ID sequence following a week without new updates.
OFFSET_LIFETIME = 25 * 60 * 60


def telegram_from_env():
    # Private chat only: in a Telegram DM, sender user ID equals chat ID.
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not chat.isascii() or not chat.isdecimal() or not int(chat):
        raise ValueError("Set TELEGRAM_CHAT_ID to your positive numeric private-chat ID.")
    return Telegram(os.environ.get("TELEGRAM_BOT_TOKEN")), int(chat)


def one_delivery(client, chat, engine, db, ref, *, now, mode="scheduled", revision_hint=False, lang=None):
    current = engine.current()
    if engine.paused() or current is None:
        return {"status": "paused" if engine.paused() else "complete"}
    tid = current["topic_id"]
    lang = Preferences(engine).language() if lang is None else lang
    if mode == "gentle":
        text = (f"সময় হলে পড়তে পারো। বর্তমান lesson: {current['title']}। খুলতে /today দাও।"
                if lang == "bn" else
                f"If you have study time, your current topic is {current['title']}. Use /today whenever you're ready.")
    else:
        text = format_lesson(current, engine.mode(), lesson_url(tid, ref), lang=lang)
    if revision_hint and engine.due():
        text += ("\n\nসময় থাকলে ছোট্ট revision-এর জন্য /revision দাও।" if lang == "bn"
                 else "\n\nOptional: use /revision for a short recall exercise.")
    return deliver(client, chat, db, now.astimezone(DHAKA).date(), [tid], text)


def take_update(db, update_id, *, timestamp=None):
    timestamp = int(time.time()) if timestamp is None else timestamp
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS bot_state (
            singleton INTEGER PRIMARY KEY CHECK(singleton=1), offset INTEGER NOT NULL,
            received_at INTEGER NOT NULL)""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(bot_state)")}
        if "received_at" not in columns:
            conn.execute("ALTER TABLE bot_state ADD COLUMN received_at INTEGER")
        conn.execute("DELETE FROM bot_state WHERE received_at IS NULL OR received_at <= ?",
                     (timestamp - OFFSET_LIFETIME,))
        if update_id is not None:
            n = conn.execute("""INSERT INTO bot_state VALUES (1,?,?)
                 ON CONFLICT(singleton) DO UPDATE
                 SET offset=excluded.offset, received_at=excluded.received_at
                 WHERE excluded.offset > bot_state.offset""", (update_id + 1, timestamp)).rowcount
            return n == 1
        row = conn.execute("SELECT offset FROM bot_state WHERE singleton=1").fetchone()
        return row[0] if row else None


def automatic_delivery(client, chat, engine, prefs, db, ref, *, now, coach=None):
    mode = prefs.automatic_mode(now)
    if mode is None or engine.current() is None:
        return {"status": "skipped"}
    if coach is not None and mode == "scheduled" and coach_enabled(prefs):
        topic = engine.current()
        base = format_lesson(topic, engine.mode(), lesson_url(topic["topic_id"], ref), lang=prefs.language())
        if prefs.get()["revision_hint"] and engine.due():
            base += ("\n\nসময় থাকলে ছোট্ট revision-এর জন্য /revision দাও।" if prefs.language() == "bn"
                     else "\n\nOptional: use /revision for a short recall exercise.")
        return deliver_coach(client, chat, engine, prefs, coach, db, now=now, base=base)
    return one_delivery(client, chat, engine, db, ref, now=now, mode=mode,
                        revision_hint=bool(prefs.get()["revision_hint"]), lang=prefs.language())


def handle_updates(client, chat, bot, db, updates):
    for update in updates:
        if isinstance(update, dict) and type(update.get("update_id")) is int:
            # Take each command at most once; a crash may leave its reply unsent.
            if not take_update(db, update["update_id"]):
                continue
            response = bot.handle_update(update)
            if response:
                for part in split_text(response):
                    client.send(chat, part)


def poll_step(client, chat, bot, engine, prefs, db, ref, attempted, *, now, followup_attempted=None, coach=None):
    # Read queued commands before evaluating delivery, particularly after downtime.
    # A full response may have more updates behind it (Telegram's default limit: 100).
    queued = client.updates(offset=take_update(db, None), timeout=0)
    handle_updates(client, chat, bot, db, queued)
    if len(queued) >= 100:
        return attempted
    current_time = now()
    if attempted != current_time.date():
        result = automatic_delivery(client, chat, engine, prefs, db, ref, now=current_time, coach=coach)
        if result["status"] != "skipped":
            attempted = current_time.date()
            print("Study notification:", result["status"], flush=True)
    if coach is not None and followup_attempted is not None:
        local = current_time.astimezone(DHAKA)
        if local.hour in HOURS and local.minute < 30 and followup_attempted.get(local.hour) != local.date():
            result = deliver_coach(client, chat, engine, prefs, coach, db, now=current_time)
            if result["status"] != "skipped":
                followup_attempted[local.hour] = local.date()
                print("Coach follow-up:", result["status"], flush=True)
        watch = watch_slot(local)
        if watch is not None and followup_attempted.get("watch") != watch:
            result = watch_coach(client, chat, engine, prefs, coach, db, now=current_time)
            if result["status"] != "skipped":
                followup_attempted["watch"] = watch
                if result["status"] != "quiet":
                    print("GitHub practice update:", result["status"], flush=True)
    handle_updates(client, chat, bot, db, client.updates(offset=take_update(db, None), timeout=20))
    return attempted


def run_polling(client, chat, engine, modules, db, ref):
    prefs = Preferences(engine)
    bot = Bot(engine, modules, chat, ref, preferences=prefs)
    attempted = None
    followup_attempted = {}
    while True:
        try:
            attempted = poll_step(client, chat, bot, engine, prefs, db, ref, attempted,
                                  now=lambda: datetime.now(DHAKA), followup_attempted=followup_attempted, coach=bot.coach)
        except TelegramError as error:
            print(str(error), flush=True)
            time.sleep(10)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Private SQLite database outside the repo")
    parser.add_argument("--ref", default=DEFAULT_REF, help="Git ref used for lesson links")
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("preview", "progress", "report", "deliver"):
        sub.add_parser(name)
    for name in ("calendar-preview", "calendar-sync"):
        cal = sub.add_parser(name)
        cal.add_argument("--date", required=True)
        cal.add_argument("--start-time", required=True)
        cal.add_argument("--reminder-minutes", type=int)
        if name == "calendar-sync":
            cal.add_argument("--activate", action="store_true")
            cal.add_argument("--calendar-id", default="primary")
    sub.add_parser("poll")
    sub.add_parser("register-commands", help="Update the Telegram command menu; sends no chat messages")
    try:
        args = parser.parse_args(argv)
        modules = load_modules()
        engine = Engine(args.db, modules)
        args.db = engine.path
        if args.action == "preview":
            current = engine.current()
            lang = Preferences(engine).language()
            if current:
                print(format_lesson(current, engine.mode(), lesson_url(current["topic_id"], args.ref), lang=lang))
            elif engine.deferred():
                print("এখন কোনো lesson খোলা নেই। সরিয়ে রাখা lesson-এ ফিরতে /return দাও।" if lang == "bn"
                      else "No active topic. Use /return to resume one you set aside.")
            else:
                print("Curriculum-এর সব lesson শেষ।" if lang == "bn" else "All curriculum topics are complete.")
        elif args.action in ("progress", "report"):
            print(json.dumps(engine.status() if args.action == "progress" else engine.weekly(),
                             ensure_ascii=False, indent=2))
        elif args.action in ("calendar-preview", "calendar-sync"):
            current = engine.current()
            if current is None:
                raise ValueError("No current topic. Use /return to pick up a topic you set aside.")
            now = datetime.now(DHAKA)
            when = datetime.fromisoformat(f"{args.date}T{args.start_time}").replace(tzinfo=DHAKA)
            prefs = Preferences(engine)
            result = sync_event(
                current, mode=engine.mode(), date=args.date, start_time=args.start_time,
                lesson_link=lesson_url(current["topic_id"], args.ref),
                activate=getattr(args, "activate", False), calendar_id=getattr(args, "calendar_id", "primary"),
                now=now, blocked=prefs.blocked(now) or prefs.blocked(when),
                reminder_minutes=args.reminder_minutes,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            client, chat = telegram_from_env()
            if args.action == "register-commands":
                print("Telegram command menu:", ", ".join(register_commands(client)))
                return 0
            if args.action == "deliver":
                result = one_delivery(client, chat, engine, args.db, args.ref, now=datetime.now(DHAKA))
                print("Manual daily delivery:", result["status"])
                return int(result["status"] not in {"delivered", "paused", "complete"})
            run_polling(client, chat, engine, modules, args.db, args.ref)
    except (TelegramError, ValueError, CalendarHTTPError, CalendarSafetyError) as error:
        parser.exit(1, f"{error}\n")
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
