"""Local, single-learner study state. Viewing a lesson never advances it."""
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
import os
import re
import sqlite3
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from automation.assessment import grade, questions, score

MODES = ("quick", "standard", "deep")
REVISION_INTERVALS = (1, 3, 7, 14, 30)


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


class Engine:
    """Progress for ordered (module ID, lesson list) pairs from load_modules()."""

    def __init__(self, path, modules, *, today=None):
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        self._today = today if today is not None else _local_today
        self._lessons = {}
        self._modules = {}
        for module, lessons in modules:
            self._modules[module] = [lesson["topic_id"] for lesson in lessons]
            for lesson in lessons:
                topic_id = lesson["topic_id"]
                if topic_id in self._lessons:
                    raise ValueError(f"Duplicate topic ID: {topic_id}")
                self._lessons[topic_id] = lesson
        with self._db() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY CHECK(id = 1),
                    mode TEXT NOT NULL DEFAULT 'standard',
                    paused INTEGER NOT NULL DEFAULT 0
                );
                INSERT OR IGNORE INTO settings(id) VALUES (1);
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

    def _current(self, conn):
        done = {row[0] for row in conn.execute(
            "SELECT topic_id FROM progress WHERE completed_date IS NOT NULL")}
        return next((lesson for key, lesson in self._lessons.items() if key not in done), None)

    def current(self):
        with self._db() as conn:
            return self._current(conn)

    def _active(self, conn):
        if self._settings(conn)["paused"]:
            raise ValueError("Study is paused. Resume before recording progress.")
        current = self._current(conn)
        if current is None:
            raise ValueError("All lessons are complete.")
        topic_id = current["topic_id"]
        conn.execute("INSERT OR IGNORE INTO progress(topic_id) VALUES (?)", (topic_id,))
        return current, topic_id

    @staticmethod
    def _log(conn, day):
        conn.execute("INSERT OR IGNORE INTO study_dates(day) VALUES (?)", (day,))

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
            self._log(conn, day)
            return lesson

    def _due(self, conn, day):
        return [
            {"topic_id": row["topic_id"], "title": self._lessons[row["topic_id"]]["title"],
             "due_date": row["review_date"], "stage": row["review_stage"]}
            for row in conn.execute("""
                SELECT topic_id, review_date, review_stage FROM progress
                WHERE review_date <= ? ORDER BY review_date, topic_id
                """, (day,)) if row["topic_id"] in self._lessons
        ]

    def due(self):
        with self._db() as conn:
            return self._due(conn, self._date().isoformat())

    def revision(self, topic_id, success):
        if type(success) is not bool:
            raise ValueError("Revision success must be true or false.")
        today = self._date()
        day = today.isoformat()
        with self._db(write=True) as conn:
            if self._settings(conn)["paused"]:
                raise ValueError("Study is paused. Resume before recording revision.")
            row = conn.execute(
                "SELECT review_date, review_stage FROM progress WHERE topic_id=?", (topic_id,)).fetchone()
            if (topic_id not in self._lessons or row is None or row["review_date"] is None
                    or row["review_date"] > day):
                raise ValueError("This topic has no revision due yet.")
            stage = row["review_stage"] + 1 if success else 0
            next_day = ((today + timedelta(days=REVISION_INTERVALS[stage])).isoformat()
                        if stage < len(REVISION_INTERVALS) else None)
            conn.execute("UPDATE progress SET review_date=?, review_stage=? WHERE topic_id=?",
                         (next_day, stage, topic_id))
            conn.execute("INSERT INTO revision_log VALUES (?, ?, ?, ?)",
                         (topic_id, day, success, next_day))
            self._log(conn, day)
            return next_day

    @staticmethod
    def _streak(days, today):
        active = set(days)
        if today.isoformat() not in active:
            today -= timedelta(days=1)
        streak = 0
        while today.isoformat() in active:
            streak += 1
            today -= timedelta(days=1)
        return streak

    def _status(self, conn, today):
        settings = self._settings(conn)
        current = self._current(conn)
        row = conn.execute("SELECT * FROM progress WHERE topic_id=?",
                           (current["topic_id"],)).fetchone() if current else None
        completed = sum(r[0] in self._lessons for r in conn.execute(
            "SELECT topic_id FROM progress WHERE completed_date IS NOT NULL"))
        days = [r[0] for r in conn.execute("SELECT day FROM study_dates ORDER BY day")]
        return {
            "mode": settings["mode"], "paused": bool(settings["paused"]), "current": current,
            "total": len(self._lessons), "completed": completed,
            "practice_confirmed": bool(row and row["practice_date"]),
            "assessment_confirmed": bool(row and row["assessment_date"]),
            "practice_url": row["practice_url"] if row else None,
            "due_count": len(self._due(conn, today.isoformat())), "streak": self._streak(days, today),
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
            "priority": ("Review due topics, then work on the current topic." if report["due"] else
                         "Continue the current topic at your chosen pace." if current else "Revisit a topic or try an independent exercise.")
        }
