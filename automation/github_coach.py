"""Read-only practice evidence for the learner's public AI-Engineering repository.

Only commit metadata and bounded Python source are read. No code is executed,
no source/output is persisted, and evidence never writes learning completion.
"""
import ast
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from contextlib import closing
from pathlib import PurePosixPath
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from automation.coach_rubrics import MARKERS, RELATED_ML, coverage

REPO = "by-naim/AI-Engineering"
USER = "by-naim"
API = "https://api.github.com/repos/" + REPO
MAX_FILE = 3 * 1024 * 1024
MAX_RESPONSE = 2 * 1024 * 1024
MAX_COMMITS = 4
# Main HEAD observed when this personal learning tracker was requested.
# This establishes a forward-only baseline without overlooking pushes made before deployment.
INITIAL_CURSOR = "570852023c2aad53aadd0f23d494a523d15e1010"
MAX_FILES = 12
SHA = re.compile(r"[a-f0-9]{40}\Z")


class GitHubUnavailable(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise GitHubUnavailable("GitHub redirected the request")


class GitHubRead:
    """Public repository GET-only client; no token or third party dependency."""
    def __init__(self, transport=None, raw_transport=None):
        self.transport = transport or self._transport
        self.raw_transport = raw_transport or self._raw_transport

    def _read(self, url, accept, limit):
        request = Request(url, headers={"Accept": accept,
                                       "User-Agent": "AI-Engineering-learning-coach"})
        try:
            with build_opener(NoRedirect()).open(request, timeout=5) as response:
                raw = response.read(limit + 1)
            return raw if len(raw) <= limit else None
        except (OSError, ValueError, TypeError):
            raise GitHubUnavailable("GitHub read unavailable") from None

    def _transport(self, url):
        raw = self._read(url, "application/vnd.github+json", MAX_RESPONSE)
        if raw is None:
            raise GitHubUnavailable("GitHub response exceeded limit")
        try:
            return json.loads(raw)
        except (ValueError, TypeError):
            raise GitHubUnavailable("Invalid GitHub response") from None

    def _raw_transport(self, url):
        # Raw media type supports notebooks larger than the base64 contents limit.
        return self._read(url, "application/vnd.github.raw+json", MAX_FILE)

    def commits(self, limit=100):
        rows = self.transport(API + "/commits?" + urlencode({"sha": "main", "per_page": limit}))
        if not isinstance(rows, list) or not rows or any(not isinstance(r, dict) or not SHA.fullmatch(str(r.get("sha"))) for r in rows):
            raise GitHubUnavailable("GitHub commit history unavailable")
        return rows

    def head(self):
        return self.commits(limit=1)[0]["sha"]

    def commit(self, sha):
        if not SHA.fullmatch(sha):
            raise GitHubUnavailable("Invalid commit identifier")
        row = self.transport(API + "/commits/" + sha)
        if not isinstance(row, dict) or row.get("sha") != sha or not isinstance(row.get("files"), list):
            raise GitHubUnavailable("GitHub commit details unavailable")
        return row

    def source(self, path, sha):
        # GitHub paths returned by the commit endpoint are data, never URLs.
        if not SHA.fullmatch(sha) or not path or path.startswith("/") or ".." in PurePosixPath(path).parts:
            raise GitHubUnavailable("Invalid source path")
        raw = self.raw_transport(API + "/contents/" + quote(path, safe="/") + "?" + urlencode({"ref": sha}))
        if raw is None or (isinstance(raw, bytes) and len(raw) > MAX_FILE):
            return None, "oversized_or_unsupported"
        if not isinstance(raw, bytes):
            raise GitHubUnavailable("Invalid raw source response")
        try:
            return raw.decode("utf-8"), "ok"
        except UnicodeDecodeError:
            return None, "invalid_source"


def source_digest(path, text):
    """Fingerprint only source, excluding notebook outputs and metadata."""
    if text is None:
        return None
    try:
        if path.lower().endswith(".ipynb"):
            notebook = json.loads(text)
            cells = notebook["cells"]
            blocks = []
            for cell in cells:
                if cell.get("cell_type") == "code":
                    src = cell.get("source", "")
                    blocks.append("".join(src) if isinstance(src, list) else src)
            text = json.dumps(blocks, ensure_ascii=False)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
        return None


def code_markers(path, text):
    """AST-only, never execute; ignore comments, literals, markdown and outputs."""
    if text is None:
        return set(), "unread"
    try:
        if path.lower().endswith(".ipynb"):
            notebook = json.loads(text)
            if not isinstance(notebook, dict) or not isinstance(notebook.get("cells"), list):
                return set(), "invalid_notebook"
            blocks = []
            for cell in notebook["cells"]:
                if isinstance(cell, dict) and cell.get("cell_type") == "code":
                    src = cell.get("source", "")
                    if isinstance(src, list) and all(isinstance(line, str) for line in src):
                        src = "".join(src)
                    if isinstance(src, str):
                        # Do not interpret other language cell magics as Python.
                        if src.lstrip().startswith("%%"):
                            continue
                        blocks.append("\n".join(line for line in src.splitlines() if not line.lstrip().startswith(("%", "!"))))
        else:
            blocks = [text]
    except (ValueError, TypeError, RecursionError):
        return set(), "invalid_notebook"
    found, parsed, failed = set(), False, False
    for block in blocks:
        if not block.strip():
            continue
        try:
            tree = ast.parse(block)
        except (SyntaxError, ValueError, RecursionError):
            failed = True
            continue
        parsed = True
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""
                found.add("call:" + name)
                # Keyword names are static evidence only, not argument values.
                found.update("name:" + kw.arg for kw in node.keywords if kw.arg)
            elif isinstance(node, ast.Name):
                found.add("name:" + node.id)
            elif isinstance(node, ast.Attribute):
                found.add("name:" + node.attr)
            elif isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                found.add("syntax:loop")
            elif isinstance(node, ast.Assert):
                found.add("syntax:assert")
    return found & MARKERS, ("partial" if failed and parsed else "unparsed" if failed else "parsed" if parsed else "empty")


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


LEGACY = {
    "linear-regression": "machine-learning-008", "logistic-regression": "machine-learning-012",
    "gradient-descent": "machine-learning-009", "polynomial-regression": "machine-learning-010",
    "ridge-regression": "machine-learning-011", "lasso-regression": "machine-learning-011",
    "knn": "machine-learning-014", "k-nearest-neighbors": "machine-learning-014",
    "pipeline": "machine-learning-033", "pipelines": "machine-learning-033",
    "matplotlib": "foundations-005", "seaborn": "foundations-005", "numpy": "foundations-003", "pandas": "foundations-004",
}
PRACTICE_ROOT = re.compile(r"(?:0[1-9]|10)-[a-z0-9-]+\Z")


class GitHubCoach:
    def __init__(self, engine, modules, api=None, *, initial_cursor=INITIAL_CURSOR):
        self.engine = engine
        self.db = engine.path
        self.api = api or GitHubRead()
        self.lessons = {row["topic_id"]: row for _, rows in modules for row in rows}
        self.modules = modules
        self.title_aliases = {}
        for tid, lesson in self.lessons.items():
            self.title_aliases.setdefault(slug(lesson["title"]), []).append(tid)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS github_coach_state (
                    id INTEGER PRIMARY KEY CHECK(id=1), cursor TEXT, last_status TEXT NOT NULL DEFAULT 'not_started'
                );

                CREATE TABLE IF NOT EXISTS github_coach_file (
                    path TEXT PRIMARY KEY, topic TEXT, sha TEXT NOT NULL, markers TEXT NOT NULL, read_status TEXT NOT NULL, source_digest TEXT
                );
                CREATE TABLE IF NOT EXISTS github_coach_event (
                    id INTEGER PRIMARY KEY, sha TEXT NOT NULL, topic TEXT NOT NULL, reported INTEGER NOT NULL DEFAULT 0, observed_day TEXT,
                    UNIQUE(sha, topic)
                );
                CREATE TABLE IF NOT EXISTS github_coach_partial (
                    sha TEXT PRIMARY KEY, processed INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS github_coach_slot (
                    slot TEXT PRIMARY KEY, body TEXT NOT NULL, topics TEXT NOT NULL, events TEXT NOT NULL
                );
            """)
            columns = {row[1] for row in conn.execute("PRAGMA table_info(github_coach_event)")}
            if "observed_day" not in columns:
                conn.execute("ALTER TABLE github_coach_event ADD COLUMN observed_day TEXT")
            file_columns = {row[1] for row in conn.execute("PRAGMA table_info(github_coach_file)")}
            if "source_digest" not in file_columns:
                conn.execute("ALTER TABLE github_coach_file ADD COLUMN source_digest TEXT")
            if initial_cursor is not None and not SHA.fullmatch(initial_cursor):
                raise ValueError("Invalid GitHub tracking baseline")
            conn.execute("INSERT OR IGNORE INTO github_coach_state(id,cursor,last_status) VALUES (1,?,?)",
                         (initial_cursor, "baseline" if initial_cursor else "not_started"))

    def topic_for_path(self, path):
        parts = PurePosixPath(path).parts
        if not parts or PurePosixPath(path).suffix.casefold() not in (".py", ".ipynb"):
            return None
        if parts[0] == "practice":
            # The canonical path must match exactly; never assign ambiguous code to current topic.
            if len(parts) >= 4 and parts[2] in self.lessons and parts[2].rsplit("-", 1)[0] == parts[1]:
                return parts[2]
            return ""
        if not PRACTICE_ROOT.fullmatch(parts[0]):
            return None
        for part in reversed(parts[1:-1]):
            key = slug(part)
            if key in self.lessons:
                return key
            if key in LEGACY and LEGACY[key] in self.lessons:
                return LEGACY[key]
            matches = self.title_aliases.get(key, [])
            if len(matches) == 1:
                return matches[0]
        # Historical generic Python folders are not evidence of a specific Python lesson.
        return ""

    def state(self):
        with closing(sqlite3.connect(self.db)) as conn:
            cursor, status = conn.execute("SELECT cursor,last_status FROM github_coach_state WHERE id=1").fetchone()
        return cursor, status

    def _set_status(self, status):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE github_coach_state SET last_status=? WHERE id=1", (status,))

    def reset_baseline(self):
        """Explicit learner action only. Existing practice evidence remains."""
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE github_coach_state SET cursor=NULL,last_status='not_started' WHERE id=1")
            conn.execute("DELETE FROM github_coach_partial")

    def _advance(self, sha, changes, *, processed=None, observed_day=None):
        # Cursor, reviewed file indicators and event queue advance atomically.
        changed = 0
        with closing(sqlite3.connect(self.db)) as conn, conn:
            for path, previous, topic, markers, status, digest in changes:
                if previous:
                    conn.execute("DELETE FROM github_coach_file WHERE path=?", (previous,))
                prior = conn.execute("SELECT source_digest FROM github_coach_file WHERE path=?", (path,)).fetchone()
                if status == "removed":
                    conn.execute("DELETE FROM github_coach_file WHERE path=?", (path,))
                elif digest and prior and prior[0] == digest and not previous:
                    # Output-only notebook updates are not new coding evidence.
                    continue
                else:
                    conn.execute("INSERT OR REPLACE INTO github_coach_file(path,topic,sha,markers,read_status,source_digest) VALUES (?,?,?,?,?,?)",
                                 (path, topic, sha, json.dumps(sorted(markers)), status, digest))
                conn.execute("INSERT INTO github_coach_event(sha,topic,observed_day) VALUES (?,?,?) ON CONFLICT(sha,topic) DO UPDATE SET reported=0", (sha, topic or "unmapped", observed_day))
                changed += 1
            if processed is None:
                conn.execute("DELETE FROM github_coach_partial WHERE sha=?", (sha,))
                conn.execute("UPDATE github_coach_state SET cursor=? WHERE id=1", (sha,))
            else:
                conn.execute("INSERT OR REPLACE INTO github_coach_partial VALUES (?,?)", (sha, processed))
        return changed

    def scan(self, now=None):
        """Review at most four commits per scan; retain cursor on read failure."""
        cursor, _ = self.state()
        zone = ZoneInfo("Asia/Dhaka")
        observed_day = (now or datetime.now(zone)).astimezone(zone).date().isoformat()
        try:
            # Idle polling reads only the head; full bounded history is fetched
            # only after a new commit or when using a test transport.
            if hasattr(self.api, "head"):
                head = self.api.head()
                if cursor is None:
                    self._advance(head, [])
                    self._set_status("baseline")
                    return "baseline"
                if cursor == head:
                    self._set_status("current")
                    return "current"
            rows = self.api.commits()
            head = rows[0]["sha"]
            if cursor is None:
                self._advance(head, [])
                self._set_status("baseline")
                return "baseline"
            if cursor == head:
                self._set_status("current")
                return "current"
            shas = [r["sha"] for r in rows]
            if cursor not in shas:
                self._set_status("history_gap")
                return "history_gap"
            pending = list(reversed(rows[:shas.index(cursor)]))
            reviewed = 0
            budget = MAX_FILES
            for index, row in enumerate(pending[:MAX_COMMITS]):
                sha = row["sha"]
                author = row.get("author") or {}
                # Ignore merge commits (their individual commits are in the history)
                # and any authors whose linked GitHub login is not the learner.
                if not isinstance(author, dict) or str(author.get("login") or "").casefold() != USER or len(row.get("parents") or []) > 1:
                    self._advance(sha, [])
                    continue
                commit = self.api.commit(sha)
                files = commit["files"]
                if len(files) >= 300:
                    self._set_status("large_commit")
                    return "large_commit"
                selected = []
                for f in files:
                    if not isinstance(f, dict) or not isinstance(f.get("filename"), str):
                        raise GitHubUnavailable("Invalid commit file list")
                    path = f["filename"]
                    prev = f.get("previous_filename")
                    topic = self.topic_for_path(path)
                    previous_topic = self.topic_for_path(prev) if isinstance(prev, str) else None
                    if topic is not None or previous_topic is not None:
                        selected.append((f, path, prev if previous_topic is not None else None, topic, previous_topic))
                with closing(sqlite3.connect(self.db)) as conn:
                    partial = conn.execute("SELECT processed FROM github_coach_partial WHERE sha=?", (sha,)).fetchone()
                start = partial[0] if partial else 0
                end = min(start + budget, len(selected))
                changes = []
                for f, path, prev, topic, previous_topic in selected[start:end]:
                    if topic is None:  # moved outside the practice tree
                        changes.append((prev, None, previous_topic, set(), "removed", None))
                        continue
                    if f.get("status") == "removed":
                        changes.append((path, prev, topic, set(), "removed", None))
                        continue
                    if f.get("status") not in {"added", "modified", "renamed", "copied", "changed"}:
                        continue
                    source, read_status = self.api.source(path, sha)
                    markers, mark_status = code_markers(path, source)
                    changes.append((path, prev, topic, markers, mark_status if read_status == "ok" else read_status, source_digest(path, source)))
                    if prev and previous_topic != topic:
                        changes.append((prev, None, previous_topic, set(), "removed", None))
                budget -= end - start
                if end < len(selected):
                    self._advance(sha, changes, processed=end, observed_day=observed_day)
                    self._set_status("partial_history")
                    return "partial_history"
                reviewed += self._advance(sha, changes, observed_day=observed_day)
                if budget <= 0 and index + 1 < len(pending):
                    self._set_status("partial_history")
                    return "partial_history"
            result = "partial_history" if len(pending) > MAX_COMMITS else "reviewed" if reviewed else "current"
        except (GitHubUnavailable, OSError, ValueError, TypeError, AttributeError, KeyError):
            result = "unavailable"
        self._set_status(result)
        return result

    def evidence(self, topic_id):
        with closing(sqlite3.connect(self.db)) as conn:
            rows = conn.execute("SELECT path,sha,markers,read_status FROM github_coach_file WHERE topic=? ORDER BY path", (topic_id,)).fetchall()
        markers = set()
        for _, _, encoded, _ in rows:
            markers.update(json.loads(encoded))
        return {"files": rows, "markers": markers, "coverage": coverage(topic_id, markers)}

    def pending_events(self, limit=12):
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute("SELECT id,sha,topic FROM github_coach_event WHERE reported=0 ORDER BY id LIMIT ?", (limit,)).fetchall()

    def overview(self, today=None):
        today = today or datetime.now(ZoneInfo("Asia/Dhaka")).date()
        start = (today - timedelta(days=6)).isoformat()
        with closing(sqlite3.connect(self.db)) as conn:
            files, topics = conn.execute("SELECT COUNT(*), COUNT(DISTINCT topic) FROM github_coach_file WHERE topic<>''").fetchone()
            commits = conn.execute("SELECT COUNT(DISTINCT sha) FROM github_coach_event WHERE observed_day BETWEEN ? AND ?", (start, today.isoformat())).fetchone()[0]
        return {"files": files, "topics": topics, "commits_last7": commits}

    def get_slot(self, slot):
        with closing(sqlite3.connect(self.db)) as conn:
            row = conn.execute("SELECT body,topics,events FROM github_coach_slot WHERE slot=?", (slot,)).fetchone()
        return (row[0], json.loads(row[1]), json.loads(row[2])) if row else None

    def save_slot(self, slot, body, topics, events):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT OR IGNORE INTO github_coach_slot VALUES (?,?,?,?)",
                         (slot, body, json.dumps(topics), json.dumps(events)))
        return self.get_slot(slot)

    def watch_message_count(self, day):
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute("SELECT COUNT(*) FROM github_coach_slot WHERE slot LIKE ? AND body<>''",
                                (day + "-watch-%",)).fetchone()[0]

    def mark_reported(self, events):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.executemany("UPDATE github_coach_event SET reported=1 WHERE id=?", [(event,) for event in events])

    def related(self, topic_id):
        authored = self.lessons.get(topic_id, {}).get("related_topics")
        if authored is not None:
            return [self.lessons[tid] for tid in authored if tid != topic_id and tid in self.lessons]
        if topic_id.startswith("machine-learning-"):
            return [self.lessons["machine-learning-" + key] for key in RELATED_ML.get(topic_id.rsplit("-", 1)[1], ()) if "machine-learning-" + key in self.lessons]
        for _, lessons in self.modules:
            ids = [x["topic_id"] for x in lessons]
            if topic_id in ids:
                i = ids.index(topic_id)
                return [x for x in lessons[max(0, i-1):i+2] if x["topic_id"] != topic_id]
        return []

    def progress(self, topic_id):
        with closing(sqlite3.connect(self.db)) as conn:
            row = conn.execute("SELECT practice_date,assessment_date,completed_date FROM progress WHERE topic_id=?", (topic_id,)).fetchone()
        return tuple(bool(x) for x in row) if row else (False, False, False)

    def previous_incomplete(self, current_id):
        with closing(sqlite3.connect(self.db)) as conn:
            rows = conn.execute("""
                SELECT n.topic_id FROM navigation_history n LEFT JOIN progress p ON n.topic_id=p.topic_id
                WHERE n.topic_id<>? AND p.completed_date IS NULL ORDER BY n.id DESC LIMIT 1
            """, (current_id,)).fetchall()
        return rows[0][0] if rows and rows[0][0] in self.lessons else None
