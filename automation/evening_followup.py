"""FadeHost 19:00 Asia/Dhaka hook; reuses the separate existing evening ledger key."""
import argparse
from datetime import datetime
from pathlib import Path

from automation.assistant import telegram_from_env
from automation.coach_messages import coach_enabled
from automation.engine import Engine
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences
from automation.telegram_delivery import deliver, evening_followup


def send_evening(db, now, client_factory=telegram_from_env):
    local = now.astimezone(DHAKA)
    if local.hour != 19 or local.minute >= 30:
        return "skipped outside evening window"
    if not db.is_file() or not db.stat().st_size:
        raise SystemExit("Persistent SQLite file is unavailable")
    engine = Engine(db, load_modules())
    prefs = Preferences(engine)
    if coach_enabled(prefs):
        return "skipped: coach uses 21:00 instead of legacy 19:00"
    rules = prefs.get()
    if rules["mode"] != "scheduled" or rules["local_time"] != "07:00" or prefs.blocked(local, rules):
        return "skipped by reminder settings"
    topic = engine.current()
    if topic is None:
        return "no active topic"
    client, chat = client_factory()
    body = evening_followup(topic, lang=prefs.language(), weekday=local.weekday())
    slot = f"{local.date().isoformat()}-evening"
    return deliver(client, chat, engine.path, slot, [topic["topic_id"]], body)["status"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    args = parser.parse_args()
    print("Evening follow-up:", send_evening(args.db, datetime.now(DHAKA)))
