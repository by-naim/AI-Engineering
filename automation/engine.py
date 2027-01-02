"""Local, single-learner study state. Viewing a lesson never advances it."""
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
import os
import re
import sqlite3
import stat
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from automation.assessment import grade, questions, score

MODES = ("quick", "standard", "deep")
REVISION_INTERVALS = (1, 3, 7, 14, 30)
REVIEW_LIMIT = 3
# New topic IDs in the 2027 roadmap expansion. Preserve the implicit active
# lesson only when an existing DB is upgraded from the preceding curriculum.
ENGINEERING_2027_ADDITIONS = frozenset({
    "foundations-011", "foundations-012", "foundations-013", "foundations-014",
    "foundations-015", "llm-016", "modern-ai-013", "modern-ai-014",
    "applied-ai-011", "applied-ai-012", "applied-ai-013",
})


def _local_today():
    return datetime.now(ZoneInfo("Asia/Dhaka")).date()


def _check_practice_url(url):
    if not isinstance(url, str) or any(c.isspace() for c in url):
        raise ValueError("Practice URL must link to a GitHub commit.")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != "github.com"
            or parsed.query or parsed.fragment or not re.fullmatch(
                r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/commit/[0-9a-fA-F]{7,40}", parsed.path)):
        raise ValueError("Practice URL must link to a GitHub commit.")
    return url


def private_database_path(path):
    """Refuse repository paths and existing nonprivate files before SQLite opens them."""
    requested = Path(path).expanduser().absolute()
    resolved = requested.resolve()
    checkout = Path(__file__).resolve().parents[1]
    for candidate in (requested, resolved):
        if candidate.is_relative_to(checkout) or any((p / ".git").is_file() or (p / ".git/HEAD").is_file() for p in candidate.parents):
            raise ValueError("Keep the private progress database outside Git repositories.")
    if requested.is_symlink():
        raise ValueError("Use a regular private database file, not a symbolic link.")
    resolved.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        fd = os.open(resolved, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except FileExistsError:
        info = resolved.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Use a private regular database file with no hard links.")
        if os.name == "posix" and (info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) & 0o077):
            raise ValueError("The database must belong to this user with owner-only permissions (chmod 600).")
    else:
        os.close(fd)
    return resolved


class Engine:
    """Progress for ordered (module ID, lesson list) pairs from load_modules()."""

    def __init__(self, path, modules, *, today=None):
        self.path = private_database_path(path)
        self._today = today if today is not None else _local_today
        self._lessons = {}
        self._modules = {}
        self._topic_modules = {}
        for module, lessons in modules:
            self._modules[module] = [lesson["topic_id"] for lesson in lessons]
            for lesson in lessons:
                topic_id = lesson["topic_id"]
                if topic_id in self._lessons:
                    raise ValueError(f"Duplicate topic ID: {topic_id}")
                self._lessons[topic_id] = lesson
                self._topic_modules[topic_id] = module
        with self._db() as conn:
            had_sequence = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='learning_sequence'").fetchone() is not None
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY CHECK(id = 1),
                    mode TEXT NOT NULL DEFAULT 'standard',
                    paused INTEGER NOT NULL DEFAULT 0
                );
                INSERT OR IGNORE INTO settings(id) VALUES (1);
                CREATE TABLE IF NOT EXISTS learning_sequence (
                    id INTEGER PRIMARY KEY CHECK(id = 1),
                    selected_topic TEXT,
                    weekly_intention INTEGER
                );
                INSERT OR IGNORE INTO learning_sequence(id) VALUES (1);
                CREATE TABLE IF NOT EXISTS navigation_state (
                    id INTEGER PRIMARY KEY CHECK(id=1),
                    direct_selection INTEGER NOT NULL DEFAULT 0 CHECK(direct_selection IN (0,1))
                );
                INSERT OR IGNORE INTO navigation_state(id) VALUES (1);
                CREATE TABLE IF NOT EXISTS navigation_history (
                    id INTEGER PRIMARY KEY,
                    topic_id TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS deferred_topics (topic_id TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS progress (
                    topic_id TEXT PRIMARY KEY,
                    practice_date TEXT,
                    practice_url TEXT,
                    assessment_date TEXT,
                    assessment_score REAL,
                    completed_date TEXT,
                    review_date TEXT,
                    review_stage INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS study_dates (day TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS learning_activity (
                    day TEXT NOT NULL,
                    topic_id TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN
                        ('study', 'practice', 'assessment', 'completion', 'revision')),
                    PRIMARY KEY (day, topic_id, kind)
                );
                CREATE TABLE IF NOT EXISTS weak_concepts (
                    topic_id TEXT NOT NULL, question_index INTEGER NOT NULL, prompt TEXT NOT NULL,
                    last_missed TEXT NOT NULL, PRIMARY KEY (topic_id, question_index)
                );
                CREATE TABLE IF NOT EXISTS revision_log (
                    topic_id TEXT NOT NULL,
                    day TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    next_due_date TEXT,
                    PRIMARY KEY (topic_id, day)
                );
            """)
            # Backfill only activity with an attributable historical event date.
            # Existing progress rows contain the latest practice/assessment, not
            # every historical attempt; do not infer more from them.
            for column, kind in (
                ("practice_date", "practice"),
                ("assessment_date", "assessment"),
                ("completed_date", "completion"),
            ):
                conn.execute(f"""
                    INSERT OR IGNORE INTO learning_activity (day, topic_id, kind)
                    SELECT {column}, topic_id, ? FROM progress WHERE {column} IS NOT NULL
                """, (kind,))
            conn.execute("""
                INSERT OR IGNORE INTO learning_activity (day, topic_id, kind)
                SELECT day, topic_id, 'revision' FROM revision_log
            """)
            self._preserve_curriculum_selection(conn, had_sequence)

    def _preserve_curriculum_selection(self, conn, had_sequence):
        """One-time additive migration; never creates completion or study activity."""
        if not ENGINEERING_2027_ADDITIONS.issubset(self._lessons):
            return
        conn.execute("CREATE TABLE IF NOT EXISTS curriculum_upgrades (name TEXT PRIMARY KEY)")
        if conn.execute("SELECT 1 FROM curriculum_upgrades WHERE name='engineering-2027'").fetchone():
            return
        if had_sequence:
            selected = self._selection(conn)["selected_topic"]
            unavailable = self._done_ids(conn) | self._deferred_ids(conn)
            valid_selection = selected in self._lessons and (
                selected not in unavailable or (self._is_direct(conn) and selected in self._done_ids(conn)))
            if not valid_selection:
                previous = next((tid for tid in self._lessons if tid not in unavailable
                                 and tid not in ENGINEERING_2027_ADDITIONS), None)
                current = self._current(conn)
                if previous and current and current["topic_id"] != previous:
                    conn.execute("UPDATE learning_sequence SET selected_topic=? WHERE id=1", (previous,))
                    # Continue forward from the previous active lesson instead of
                    # forcing new foundation work in the middle of an active track.
                    self._set_direct(conn, True)
        conn.execute("INSERT INTO curriculum_upgrades VALUES ('engineering-2027')")

    @contextmanager
    def _db(self, write=False):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _date(self):
        result = self._today() if callable(self._today) else self._today
        if not isinstance(result, date) or isinstance(result, datetime):
            raise ValueError("today must be a date or callable returning a date.")
        return result

    @staticmethod
    def _settings(conn):
        return conn.execute("SELECT mode, paused FROM settings WHERE id=1").fetchone()

    def mode(self):
        with self._db() as conn:
            return self._settings(conn)["mode"]

    def paused(self):
        with self._db() as conn:
            return bool(self._settings(conn)["paused"])

    def set_mode(self, mode):
        if mode not in MODES:
            raise ValueError("Choose quick, standard, or deep.")
        with self._db(write=True) as conn:
            conn.execute("UPDATE settings SET mode=? WHERE id=1", (mode,))

    def set_paused(self, paused):
        if type(paused) is not bool:
            raise ValueError("Paused must be true or false.")
        with self._db(write=True) as conn:
            conn.execute("UPDATE settings SET paused=? WHERE id=1", (paused,))

    def _selection(self, conn):
        return conn.execute("SELECT selected_topic,weekly_intention FROM learning_sequence WHERE id=1").fetchone()

    def weekly_intention(self):
        """Return the optional number of sessions desired per week."""
        with self._db() as conn:
            return self._selection(conn)["weekly_intention"]

    def set_weekly_intention(self, sessions):
        """Set a flexible intention; None clears it, never a completion quota."""
        if sessions is not None and (type(sessions) is not int or sessions < 1):
            raise ValueError("Choose a positive number of sessions, or leave the intention unset.")
        with self._db(write=True) as conn:
            conn.execute("UPDATE learning_sequence SET weekly_intention=? WHERE id=1", (sessions,))

    def _deferred_ids(self, conn):
        return {row[0] for row in conn.execute("SELECT topic_id FROM deferred_topics")}

    def _done_ids(self, conn):
        return {row[0] for row in conn.execute(
            "SELECT topic_id FROM progress WHERE completed_date IS NOT NULL")}

    def _current(self, conn):
        unavailable = self._done_ids(conn) | self._deferred_ids(conn)
        selected = self._selection(conn)["selected_topic"]
        if selected in self._lessons and (selected not in unavailable or (
                self._is_direct(conn) and selected in self._done_ids(conn))):
            return self._lessons[selected]
        return next((lesson for key, lesson in self._lessons.items() if key not in unavailable), None)

    @staticmethod
    def _is_direct(conn):
        return bool(conn.execute("SELECT direct_selection FROM navigation_state WHERE id=1").fetchone()[0])

    @staticmethod
    def _set_direct(conn, value):
        conn.execute("UPDATE navigation_state SET direct_selection=? WHERE id=1", (int(value),))

    def _remember(self, conn, current):
        if current is None:
            return
        tid = current["topic_id"]
        last = conn.execute("SELECT topic_id FROM navigation_history ORDER BY id DESC LIMIT 1").fetchone()
        if last is None or last[0] != tid:
            conn.execute("INSERT INTO navigation_history(topic_id) VALUES (?)", (tid,))
        # Keep a bounded, private navigation stack, not a study activity log.
        conn.execute("DELETE FROM navigation_history WHERE id NOT IN (SELECT id FROM navigation_history ORDER BY id DESC LIMIT 200)")

    def topic_catalog(self):
        """Read-only, consistent completion and activity state in curriculum order."""
        with self._db() as conn:
            done, deferred = self._done_ids(conn), self._deferred_ids(conn)
            current = self._current(conn)
            active = current["topic_id"] if current else None
            rows = {row["topic_id"]: row for row in conn.execute(
                "SELECT topic_id, practice_date, assessment_date FROM progress")}
            return [{"topic_id": tid, "title": lesson["title"], "module": self._topic_modules[tid],
                     "completed": tid in done, "active": tid == active, "deferred": tid in deferred,
                     "started": bool(tid in rows and (rows[tid]["practice_date"] or rows[tid]["assessment_date"]))}
                    for tid, lesson in self._lessons.items()]

    def _navigate(self, conn, topic_id):
        # Selecting an incomplete topic explicitly resumes it if it was deferred.
        # Other unfinished topics remain untouched, and finished ones are read-only.
        conn.execute("DELETE FROM deferred_topics WHERE topic_id=?", (topic_id,))
        conn.execute("UPDATE learning_sequence SET selected_topic=? WHERE id=1", (topic_id,))
        self._set_direct(conn, True)
        return self._lessons[topic_id]

    def goto_topic(self, topic_id):
        with self._db(write=True) as conn:
            if topic_id not in self._lessons:
                raise ValueError("Use /goto TOPIC_ID with a valid topic ID.")
            current = self._current(conn)
            if current is None or current["topic_id"] != topic_id:
                self._remember(conn, current)
            return self._navigate(conn, topic_id)

    def back_topic(self):
        with self._db(write=True) as conn:
            current = self._current(conn)
            active = current["topic_id"] if current else None
            for row in conn.execute("SELECT id,topic_id FROM navigation_history ORDER BY id DESC").fetchall():
                conn.execute("DELETE FROM navigation_history WHERE id=?", (row["id"],))
                if row["topic_id"] != active and row["topic_id"] in self._lessons:
                    return self._navigate(conn, row["topic_id"])
            return None

    def is_completed(self, topic_id):
        with self._db() as conn:
            return topic_id in self._done_ids(conn)

    def current(self):
        with self._db() as conn:
            return self._current(conn)

    def deferred(self):
        """Show intentionally deferred topics in curriculum order, without deadlines."""
        with self._db() as conn:
            parked = self._deferred_ids(conn)
            return [lesson for key, lesson in self._lessons.items() if key in parked]

    def defer_current(self):
        """Set the current topic aside without clearing practice or assessment."""
        with self._db(write=True) as conn:
            lesson = self._current(conn)
            if lesson is None:
                raise ValueError("No current topic to set aside.")
            if lesson["topic_id"] in self._done_ids(conn):
                raise ValueError("This topic is already completed. Use /goto or /back to switch topics.")
            self._remember(conn, lesson)
            conn.execute("INSERT OR IGNORE INTO deferred_topics VALUES (?)", (lesson["topic_id"],))
            conn.execute("UPDATE learning_sequence SET selected_topic=NULL WHERE id=1")
            self._set_direct(conn, False)
            return lesson

    def _select(self, conn, topic_id):
        if topic_id not in self._lessons or topic_id in self._done_ids(conn):
            raise ValueError("Choose an incomplete topic from the curriculum.")
        current = self._current(conn)
        if current is not None and current["topic_id"] != topic_id:
            self._remember(conn, current)
            if current["topic_id"] not in self._done_ids(conn):
                conn.execute("INSERT OR IGNORE INTO deferred_topics VALUES (?)", (current["topic_id"],))
        conn.execute("DELETE FROM deferred_topics WHERE topic_id=?", (topic_id,))
        conn.execute("UPDATE learning_sequence SET selected_topic=? WHERE id=1", (topic_id,))
        self._set_direct(conn, False)
        return self._lessons[topic_id]

    def select_topic(self, topic_id):
        """Make an incomplete topic active, intentionally setting the prior one aside."""
        with self._db(write=True) as conn:
            return self._select(conn, topic_id)

    def resume_topic(self, topic_id=None):
        """Recall a deferred topic; without an ID, resume the first parked one."""
        with self._db(write=True) as conn:
            parked = self._deferred_ids(conn)
            if topic_id is None:
                topic_id = next((key for key in self._lessons if key in parked), None)
            if topic_id not in parked or topic_id not in self._lessons:
                raise ValueError("Choose a topic you set aside.")
            return self._select(conn, topic_id)

    def _active(self, conn):
        current = self._current(conn)
        if current is None:
            if self._deferred_ids(conn):
                raise ValueError("Resume a topic you set aside before recording progress.")
            raise ValueError("All lessons are complete.")
        topic_id = current["topic_id"]
        if topic_id in self._done_ids(conn):
            raise ValueError("This topic is already completed. Use /goto or /back to switch topics.")
        conn.execute("INSERT OR IGNORE INTO progress(topic_id) VALUES (?)", (topic_id,))
        return current, topic_id

    @staticmethod
    def _log(conn, day):
        conn.execute("INSERT OR IGNORE INTO study_dates(day) VALUES (?)", (day,))

    @staticmethod
    def _log_activity(conn, day, topic_id, kind):
        saved = conn.execute(
            "INSERT OR IGNORE INTO learning_activity VALUES (?, ?, ?)",
            (day, topic_id, kind),
        )
        return saved.rowcount == 1

    def record_study(self, topic_id=None):
        """Self-report real study without advancing or opening a topic."""
        day = self._date().isoformat()
        with self._db(write=True) as conn:
            if topic_id is None:
                lesson = self._current(conn)
                if lesson is None:
                    raise ValueError("Choose a topic with /heatmap log TOPIC.")
                topic_id = lesson["topic_id"]
            elif topic_id not in self._lessons:
                raise ValueError("Use /heatmap log TOPIC with a valid topic ID.")
            saved = self._log_activity(conn, day, topic_id, "study")
            self._log(conn, day)
            return saved

    def activity_heatmap(self):
        """365 Asia/Dhaka calendar days and module totals, for the private DM only."""
        today = self._date()
        first = today - timedelta(days=364)
        counts = {(first + timedelta(days=i)).isoformat(): 0 for i in range(365)}
        with self._db() as conn:
            events = conn.execute("""
                SELECT day, topic_id FROM learning_activity WHERE day BETWEEN ? AND ?
            """, (first.isoformat(), today.isoformat()))
            for day, topic_id in events:
                if day in counts and topic_id in self._topic_modules:
                    counts[day] += 1
            completed = self._done_ids(conn)
        return {
            "days": counts,
            "modules": {
                module: {"completed": len(completed.intersection(ids)), "total": len(ids)}
                for module, ids in self._modules.items()
            },
        }

    def confirm_practice(self, commit_url=None):
        if commit_url is not None:
            commit_url = _check_practice_url(commit_url)
        day = self._date().isoformat()
        with self._db(write=True) as conn:
            lesson, topic_id = self._active(conn)
            conn.execute("""
                UPDATE progress SET practice_date=?, practice_url=COALESCE(?, practice_url)
                WHERE topic_id=?
                """, (day, commit_url, topic_id))
            self._log(conn, day)
            self._log_activity(conn, day, topic_id, "practice")
            return lesson

    def confirm_assessment(self, answers=None):
        """Record self-assessment or grade objective responses at 80%.

        Submit objective responses by their 1-based printed question numbers,
        or in objective-question order. Open-ended answers are not auto-scored.
        """
        day = self._date().isoformat()
        passed = True
        with self._db(write=True) as conn:
            lesson, topic_id = self._active(conn)
            numbered = list(enumerate(questions(lesson), 1))
            objective = [(i, q) for i, q in numbered if q.objective]
            fraction = None
            if objective:
                if isinstance(answers, dict):
                    indexed = {str(key): value for key, value in answers.items()}
                    valid = {str(i) for i, _ in numbered}
                    required = {str(i) for i, _ in objective}
                    if len(indexed) != len(answers) or not required <= set(indexed) <= valid:
                        raise ValueError("Answer each objective question exactly once.")
                    submitted = [indexed[str(i)] for i, _ in objective]
                elif isinstance(answers, (list, tuple)) and len(answers) == len(objective):
                    submitted = answers
                else:
                    raise ValueError("Answer each objective question exactly once.")
                results = [grade(q, answer) for (_, q), answer in zip(objective, submitted)]
                scored = score(results)
                if scored.unsubmitted or scored.total != len(objective):
                    raise ValueError("Select a valid answer for each objective question.")
                fraction = scored.correct / scored.total
                passed = scored.correct * 5 >= scored.total * 4
                for (index, question), result in zip(objective, results):
                    if result.correct:
                        conn.execute("DELETE FROM weak_concepts WHERE topic_id=? AND question_index=?",
                                     (topic_id, index))
                    else:
                        conn.execute("INSERT OR REPLACE INTO weak_concepts VALUES (?,?,?,?)",
                                     (topic_id, index, question.prompt, day))
            elif answers is not None and not isinstance(answers, dict):
                raise ValueError("No objective answer key. Confirm your own assessment instead.")
            conn.execute("""
                UPDATE progress SET assessment_date=?, assessment_score=? WHERE topic_id=?
                """, (day if passed else None, fraction, topic_id))
            self._log(conn, day)
            # A valid scored attempt is real study even below the mastery gate.
            # Invalid submissions exit earlier and never reach this write.
            self._log_activity(conn, day, topic_id, "assessment")
        if not passed:
            raise ValueError("Objective assessment requires at least 80% correct. Try again.")
        return fraction

    def complete(self):
        today = self._date()
        day = today.isoformat()
        due = (today + timedelta(days=REVISION_INTERVALS[0])).isoformat()
        with self._db(write=True) as conn:
            lesson, topic_id = self._active(conn)
            row = conn.execute("SELECT * FROM progress WHERE topic_id=?", (topic_id,)).fetchone()
            if not row["practice_date"] or not row["assessment_date"]:
                raise ValueError("Confirm both practice and assessment before completing the lesson.")
            conn.execute("""
                UPDATE progress SET completed_date=?, review_date=?, review_stage=0
                WHERE topic_id=?
                """, (day, due, topic_id))
            self._remember(conn, lesson)
            following = None
            if self._is_direct(conn):
                ordered = list(self._lessons)
                unavailable = self._done_ids(conn) | self._deferred_ids(conn)
                following = next((tid for tid in ordered[ordered.index(topic_id)+1:] if tid not in unavailable), None)
            conn.execute("UPDATE learning_sequence SET selected_topic=? WHERE id=1", (following,))
            self._set_direct(conn, following is not None)
            self._log(conn, day)
            self._log_activity(conn, day, topic_id, "completion")
            return lesson

    def _due(self, conn, day):
        active = self._current(conn)
        active_module = self._topic_modules[active["topic_id"]] if active else None
        weak = {row[0] for row in conn.execute("SELECT DISTINCT topic_id FROM weak_concepts")}
        eligible = [row for row in conn.execute("""
            SELECT topic_id, review_date, review_stage FROM progress
            WHERE review_date <= ? ORDER BY review_date, topic_id
            """, (day,)) if row["topic_id"] in self._lessons]
        eligible.sort(key=lambda row: (row["topic_id"] not in weak,
                                       self._topic_modules[row["topic_id"]] != active_module))
        return [
            {"topic_id": row["topic_id"], "title": self._lessons[row["topic_id"]]["title"],
             "due_date": row["review_date"], "stage": row["review_stage"]}
            for row in eligible[:REVIEW_LIMIT]
        ]

    def due(self):
        """Offer a small optional review set, prioritizing weak and related topics."""
        with self._db() as conn:
            return self._due(conn, self._date().isoformat())

    def postpone_revision(self, topic_id, days=7):
        """Move a planned review later without recording a failed revision."""
        if type(days) is not int or not 1 <= days <= 365:
            raise ValueError("Choose between 1 and 365 days.")
        today = self._date()
        with self._db(write=True) as conn:
            row = conn.execute("SELECT review_date FROM progress WHERE topic_id=?", (topic_id,)).fetchone()
            if topic_id not in self._lessons or row is None or row["review_date"] is None:
                raise ValueError("This topic has no planned review.")
            next_day = (max(today, date.fromisoformat(row["review_date"])) + timedelta(days=days)).isoformat()
            conn.execute("UPDATE progress SET review_date=? WHERE topic_id=?", (next_day, topic_id))
            return next_day

    def revision(self, topic_id, success):
        if type(success) is not bool:
            raise ValueError("Revision success must be true or false.")
        today = self._date()
        day = today.isoformat()
        with self._db(write=True) as conn:
            row = conn.execute(
                "SELECT review_date, review_stage FROM progress WHERE topic_id=?", (topic_id,)).fetchone()
            if (topic_id not in self._lessons or row is None or row["review_date"] is None
                    or row["review_date"] > day):
                raise ValueError("A review is not available for this topic yet.")
            stage = row["review_stage"] + 1 if success else 0
            next_day = ((today + timedelta(days=REVISION_INTERVALS[stage])).isoformat()
                        if stage < len(REVISION_INTERVALS) else None)
            conn.execute("UPDATE progress SET review_date=?, review_stage=? WHERE topic_id=?",
                         (next_day, stage, topic_id))
            conn.execute("INSERT INTO revision_log VALUES (?, ?, ?, ?)",
                         (topic_id, day, success, next_day))
            self._log(conn, day)
            self._log_activity(conn, day, topic_id, "revision")
            return next_day

    def _status(self, conn, today):
        settings = self._settings(conn)
        current = self._current(conn)
        row = conn.execute("SELECT * FROM progress WHERE topic_id=?",
                           (current["topic_id"],)).fetchone() if current else None
        completed = sum(r[0] in self._lessons for r in conn.execute(
            "SELECT topic_id FROM progress WHERE completed_date IS NOT NULL"))
        parked = self._deferred_ids(conn)
        return {
            "mode": settings["mode"], "paused": bool(settings["paused"]), "current": current,
            "total": len(self._lessons), "completed": completed,
            "practice_confirmed": bool(row and row["practice_date"]),
            "assessment_confirmed": bool(row and row["assessment_date"]),
            "practice_url": row["practice_url"] if row else None,
            "weekly_intention": self._selection(conn)["weekly_intention"],
            "deferred_topics": [{"topic_id": key, "title": lesson["title"]}
                                for key, lesson in self._lessons.items() if key in parked],
        }

    def status(self):
        with self._db() as conn:
            return self._status(conn, self._date())

    def report(self):
        today = self._date()
        with self._db() as conn:
            result = self._status(conn, today)
            result["study_dates"] = [row[0] for row in conn.execute(
                "SELECT day FROM study_dates ORDER BY day")]
            result["due"] = self._due(conn, today.isoformat())
            result["completed_lessons"] = [
                {"topic_id": row["topic_id"], "completed_date": row["completed_date"],
                 "practice_url": row["practice_url"], "assessment_score": row["assessment_score"]}
                for row in conn.execute("""
                    SELECT topic_id, completed_date, practice_url, assessment_score FROM progress
                    WHERE completed_date IS NOT NULL ORDER BY completed_date, rowid
                    """) if row["topic_id"] in self._lessons
            ]
            result["revisions"] = [
                {"topic_id": row["topic_id"], "day": row["day"],
                 "success": bool(row["success"]), "next_due_date": row["next_due_date"]}
                for row in conn.execute("SELECT * FROM revision_log ORDER BY day, topic_id")
                if row["topic_id"] in self._lessons
            ]
            return result

    def weekly(self):
        """Windowed summary; no synthetic points or practices."""
        report = self.report()
        today = self._date()
        start = (today - timedelta(days=6)).isoformat()
        done_ids = {item["topic_id"] for item in report["completed_lessons"]}
        current = report["current"]
        with self._db() as conn:
            weak = [dict(r) for r in conn.execute("SELECT topic_id,prompt,last_missed FROM weak_concepts ORDER BY last_missed DESC,topic_id")]
            practices = [dict(r) for r in conn.execute(
                "SELECT topic_id,practice_date,practice_url FROM progress WHERE practice_date BETWEEN ? AND ? ORDER BY practice_date,topic_id",
                (start, today.isoformat()))]
        return {
            "start": start, "end": today.isoformat(),
            "current_topic": current["topic_id"] if current else None,
            "modules": {module: {"completed": len(done_ids.intersection(ids)), "total": len(ids),
                                 "percent": round(100 * len(done_ids.intersection(ids)) / len(ids), 1)}
                        for module, ids in self._modules.items() if ids},
            "completed": [item for item in report["completed_lessons"] if start <= item["completed_date"] <= today.isoformat()],
            "practices": practices,
            "weak_concepts": weak,
            "revision_results": [item for item in report["revisions"] if start <= item["day"] <= today.isoformat()],
            "due": report["due"],
            "weekly_intention": report["weekly_intention"],
            "deferred_topics": report["deferred_topics"],
            "priority": ("Continue your current topic, or try an optional review." if current else
                         "Resume a topic you set aside when you feel ready." if report["deferred_topics"] else
                         "Revisit a topic or try an independent exercise.")
        }
