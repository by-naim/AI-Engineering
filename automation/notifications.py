"""Opt-in reminder preferences and private resumable quiz state."""
import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

DHAKA = ZoneInfo("Asia/Dhaka")
MODES = ("demand", "gentle", "scheduled")
LABELS = {"demand": "On Demand", "gentle": "Gentle Reminder", "scheduled": "Scheduled Learning"}
DELIVERY_WINDOW_MINUTES = 30


def in_dhaka(now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An aware timestamp is required.")
    return now.astimezone(DHAKA)


class Preferences:
    def __init__(self, engine):
        # Engine already creates this DB with owner-only permissions on Linux.
        self.engine = engine
        self.path = engine.path
        with self._db() as c:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS notification_preferences (
                    id INTEGER PRIMARY KEY CHECK(id=1),
                    mode TEXT NOT NULL DEFAULT 'demand', local_time TEXT,
                    rest_date TEXT, snooze_until TEXT,
                    revision_hint INTEGER NOT NULL DEFAULT 0
                );
                INSERT OR IGNORE INTO notification_preferences (id) VALUES (1);
                CREATE TABLE IF NOT EXISTS interface_preferences (
                    id INTEGER PRIMARY KEY CHECK(id=1),
                    language TEXT NOT NULL DEFAULT 'bn' CHECK(language IN ('bn','en'))
                );
                INSERT OR IGNORE INTO interface_preferences (id) VALUES (1);
                CREATE TABLE IF NOT EXISTS coach_preferences (
                    id INTEGER PRIMARY KEY CHECK(id=1),
                    enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1))
                );
                INSERT OR IGNORE INTO coach_preferences(id) VALUES (1);
                CREATE TABLE IF NOT EXISTS quiz_sessions (
                    topic_id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL,
                    next_index INTEGER NOT NULL, selected TEXT NOT NULL
                );
            """)

    @contextmanager
    def _db(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        try:
            with c:
                yield c
        finally:
            c.close()

    def language(self):
        with self._db() as c:
            return c.execute("SELECT language FROM interface_preferences WHERE id=1").fetchone()[0]

    def set_language(self, language):
        if language not in {"bn", "en"}:
            raise ValueError("Use /language bn or /language en.")
        with self._db() as c:
            c.execute("UPDATE interface_preferences SET language=? WHERE id=1", (language,))

    def get(self):
        with self._db() as c:
            return dict(c.execute("SELECT mode,local_time,rest_date,snooze_until,revision_hint FROM notification_preferences WHERE id=1").fetchone())

    def set_mode(self, mode, local_time=None):
        if mode not in MODES:
            raise ValueError("Choose demand, gentle, or scheduled.")
        if mode == "demand":
            if local_time is not None:
                raise ValueError("On Demand mode does not use a time.")
        elif not isinstance(local_time, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", local_time, re.ASCII):
            raise ValueError("Choose an Asia/Dhaka time in HH:MM format.")
        with self._db() as c:
            c.execute("UPDATE notification_preferences SET mode=?,local_time=? WHERE id=1", (mode, local_time))

    def coach_enabled(self):
        with self._db() as c:
            return bool(c.execute("SELECT enabled FROM coach_preferences WHERE id=1").fetchone()[0])

    def set_coach(self, enabled):
        with self._db() as c:
            c.execute("UPDATE coach_preferences SET enabled=? WHERE id=1", (bool(enabled),))

    def revision_hints(self, enabled):
        with self._db() as c:
            c.execute("UPDATE notification_preferences SET revision_hint=? WHERE id=1", (bool(enabled),))

    def rest(self, now):
        date = in_dhaka(now).date().isoformat()
        with self._db() as c:
            c.execute("UPDATE notification_preferences SET rest_date=? WHERE id=1", (date,))

    def snooze(self, now, duration):
        match = re.fullmatch(r"([1-9][0-9]{0,3})([mh])", duration, re.ASCII)
        if not match:
            raise ValueError("Use /snooze 30m or /snooze 2h.")
        count = int(match[1]) * (60 if match[2] == "h" else 1)
        if not 1 <= count <= 10080:
            raise ValueError("Choose a snooze from 1 minute to 7 days.")
        until = in_dhaka(now).astimezone(timezone.utc) + timedelta(minutes=count)
        with self._db() as c:
            c.execute("UPDATE notification_preferences SET snooze_until=? WHERE id=1", (until.isoformat(),))
        return until.astimezone(DHAKA)

    def resume(self):
        with self._db() as c:
            c.execute("UPDATE notification_preferences SET rest_date=NULL,snooze_until=NULL WHERE id=1")
        self.engine.set_paused(False)

    def blocked(self, when, config=None):
        when = in_dhaka(when)
        config = self.get() if config is None else config
        until = config["snooze_until"]
        return (self.engine.paused() or config["rest_date"] == when.date().isoformat()
                or bool(until and when < datetime.fromisoformat(until)))

    def automatic_mode(self, now):
        now = in_dhaka(now)
        config = self.get()
        if config["mode"] == "demand" or self.blocked(now, config):
            return None
        h, m = map(int, config["local_time"].split(":"))
        due = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if due <= now < due + timedelta(minutes=DELIVERY_WINDOW_MINUTES):
            return config["mode"]
        return None

    @staticmethod
    def fingerprint(lesson):
        # A translation of feedback does not change the quiz or invalidate an old checkpoint.
        def original(value):
            if isinstance(value, dict):
                return {key: original(entry) for key, entry in value.items() if key != "explanation_bn"}
            if isinstance(value, (list, tuple)):
                return [original(entry) for entry in value]
            return value
        raw = json.dumps(original(lesson["assessment"]), sort_keys=True, ensure_ascii=False).encode()
        return hashlib.sha256(raw).hexdigest()

    def load_quiz(self, lesson):
        tid, fp = lesson["topic_id"], self.fingerprint(lesson)
        with self._db() as c:
            row = c.execute("SELECT next_index,selected FROM quiz_sessions WHERE topic_id=? AND fingerprint=?",
                            (tid, fp)).fetchone()
        return (row["next_index"], json.loads(row["selected"])) if row else None

    def save_quiz(self, lesson, index, selected):
        # Only objective choice letters are persisted; never save private free text.
        with self._db() as c:
            c.execute("INSERT OR REPLACE INTO quiz_sessions VALUES (?,?,?,?)",
                      (lesson["topic_id"], self.fingerprint(lesson), index, json.dumps(selected)))

    def clear_quiz(self, lesson):
        with self._db() as c:
            c.execute("DELETE FROM quiz_sessions WHERE topic_id=?", (lesson["topic_id"],))
