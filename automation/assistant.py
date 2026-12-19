"""Local learning assistant; preview commands never connect to Telegram."""
import argparse
import json
import os
import sqlite3
import time
from contextlib import closing
from datetime import datetime, time as wall_time
from pathlib import Path
from zoneinfo import ZoneInfo

from automation.bot import Bot
from automation.calendar_sync import preview_event
from automation.engine import Engine
from automation.lessons import lesson_url, load_modules
from automation.telegram_delivery import Telegram, TelegramError, deliver, format_lesson, split_text

DEFAULT_DB = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "ai-engineering" / "progress.sqlite3"
DEFAULT_REF = "feat/personal-learning-assistant"
DHAKA = ZoneInfo("Asia/Dhaka")


def telegram_from_env():
    # Private chat only: in a Telegram DM, sender user ID equals chat ID.
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not chat.isascii() or not chat.isdecimal() or not int(chat):
        raise ValueError("Set TELEGRAM_CHAT_ID to your positive numeric private-chat ID.")
    return Telegram(os.environ.get("TELEGRAM_BOT_TOKEN")), int(chat)


def one_delivery(client, chat, engine, db, ref, *, now):
    current = engine.current()
    if engine.paused() or current is None:
        return {"status": "paused" if engine.paused() else "complete"}
    tid = current["topic_id"]
    text = format_lesson(current, engine.mode(), lesson_url(tid, ref))
    return deliver(client, chat, db, now.astimezone(DHAKA).date(), [tid], text)


def take_update(db, update_id):
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS bot_state (
            singleton INTEGER PRIMARY KEY CHECK(singleton=1), offset INTEGER NOT NULL)""")
        if update_id is not None:
            n = conn.execute("""INSERT INTO bot_state VALUES (1,?)
                 ON CONFLICT(singleton) DO UPDATE SET offset=excluded.offset
                 WHERE excluded.offset > bot_state.offset""", (update_id + 1,)).rowcount
            return n == 1
        row = conn.execute("SELECT offset FROM bot_state WHERE singleton=1").fetchone()
        return row[0] if row else None


def run_polling(client, chat, engine, modules, db, ref, study_time=None):
    bot = Bot(engine, modules, chat, ref, study_time.isoformat(timespec="minutes") if study_time else None)
    attempted = None
    while True:
        try:
            now = datetime.now(DHAKA)
            if study_time and now.time() >= study_time and attempted != now.date() and not engine.paused():
                result = one_delivery(client, chat, engine, db, ref, now=now)
                attempted = now.date()
                print("Daily delivery:", result["status"], flush=True)
            for update in client.updates(offset=take_update(db, None), timeout=20):
                if isinstance(update, dict) and type(update.get("update_id")) is int:
                    # At-most-once command execution; a crash can leave a response unsent.
                    if not take_update(db, update["update_id"]):
                        continue
                    response = bot.handle_update(update)
                    if response:
                        for part in split_text(response):
                            client.send(chat, part)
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
    cal = sub.add_parser("calendar-preview")
    cal.add_argument("--date", required=True)
    cal.add_argument("--start-time", required=True)
    bot = sub.add_parser("poll")
    bot.add_argument("--delivery-time", type=wall_time.fromisoformat,
                     help="Explicitly enable scheduled delivery with an Asia/Dhaka HH:MM time")
    try:
        args = parser.parse_args(argv)
        if args.action == "poll" and args.delivery_time and (
            args.delivery_time.tzinfo or args.delivery_time.second or args.delivery_time.microsecond
        ):
            raise ValueError("Use local HH:MM for --delivery-time.")
        modules = load_modules()
        engine = Engine(args.db, modules)
        if args.action == "preview":
            current = engine.current()
            print(format_lesson(current, engine.mode(), lesson_url(current["topic_id"], args.ref)) if current
                  else "All curriculum topics are complete.")
        elif args.action in ("progress", "report"):
            print(json.dumps(engine.status() if args.action == "progress" else engine.weekly(),
                             ensure_ascii=False, indent=2))
        elif args.action == "calendar-preview":
            current = engine.current()
            if current is None:
                raise ValueError("No current topic; all curriculum topics are complete.")
            event = preview_event(current, mode=engine.mode(), date=args.date, start_time=args.start_time,
                                  lesson_link=lesson_url(current["topic_id"], args.ref))
            print(json.dumps(event, ensure_ascii=False, indent=2))
        else:
            client, chat = telegram_from_env()
            if args.action == "deliver":
                result = one_delivery(client, chat, engine, args.db, args.ref, now=datetime.now(DHAKA))
                print("Manual daily delivery:", result["status"])
                return int(result["status"] not in {"delivered", "paused", "complete"})
            run_polling(client, chat, engine, modules, args.db, args.ref, args.delivery_time)
    except (TelegramError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
