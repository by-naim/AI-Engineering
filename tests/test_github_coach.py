from datetime import datetime
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from automation.assistant import automatic_delivery, poll_step
from automation.bot import Bot
from automation.coach_messages import deliver_coach, topic_report, watch_coach, watch_slot
from automation.engine import Engine
from automation.evening_followup import send_evening
from automation.github_coach import GitHubCoach, GitHubRead, GitHubUnavailable, code_markers, MAX_FILES
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences

BASE, FIRST, SECOND, THIRD = (letter * 40 for letter in "abcd")
TOPIC = "machine-learning-008"
CODE = "practice/machine-learning/machine-learning-008/linear.py"
LEGACY = "02-machine-learning/02-supervised-learning/linear-regression/intro.ipynb"
SAMPLE = """from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
model = LinearRegression()
X_train, X_test, y_train, y_test = train_test_split(X, y)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
"""


def row(sha, author="by-naim", parents=None):
    return {"sha": sha, "author": {"login": author}, "parents": parents or [{"sha": BASE}]}


class API:
    def __init__(self):
        self.rows = [row(BASE)]
        self.details = {}
        self.files = {}
        self.calls = []
        self.failure = False
    def commits(self):
        self.calls.append("list")
        if self.failure:
            raise GitHubUnavailable("offline")
        return self.rows
    def commit(self, sha):
        self.calls.append(("detail", sha))
        return self.details[sha]
    def source(self, path, sha):
        self.calls.append(("source", path, sha))
        value = self.files[(path, sha)]
        if isinstance(value, Exception):
            raise value
        return value, "ok"
    def push(self, sha, paths, author="by-naim", parents=None):
        self.rows.insert(0, row(sha, author, parents))
        changes = []
        for path, value in paths.items():
            changes.append({"filename": path, "status": "modified" if value is not None else "removed"})
            self.files[(path, sha)] = value
        self.details[sha] = {"sha": sha, "files": changes}


class Telegram:
    def __init__(self):
        self.messages = []
        self.queued = []
    def send(self, chat, message):
        self.messages.append(message)
        return len(self.messages)
    def updates(self, *, offset, timeout):
        queued, self.queued = self.queued, []
        return queued


class CoachTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "state.sqlite3"
        self.modules = load_modules()
        self.engine = Engine(self.db, self.modules)
        self.api = API()
        self.coach = GitHubCoach(self.engine, self.modules, self.api, initial_cursor=BASE)
        self.prefs = Preferences(self.engine)
        self.prefs.set_mode("scheduled", "07:00")
        self.t = datetime(2026, 12, 29, 12, 0, tzinfo=DHAKA)
        self.bot = Bot(self.engine, self.modules, 42, "main", preferences=self.prefs, now=lambda: self.t, coach=self.coach)
        self.bot.command("/goto", TOPIC)
        self.telegram = Telegram()

    def send(self, hour=12, minute=0, day=29):
        return deliver_coach(self.telegram, 42, self.engine, self.prefs, self.coach, self.db,
                             now=self.t.replace(day=day,hour=hour,minute=minute))

    def test_only_practice_code_and_verified_account_linked_commits(self):
        self.api.push(FIRST, {"automation/assistant.py": "ignored", "curriculum/lessons/x.json": "ignored", CODE: SAMPLE})
        self.api.push(SECOND, {CODE: "print('not learner')"}, author="someone-else")
        self.api.push(THIRD, {"README.md": "ignored"}, parents=[{"sha": SECOND},{"sha": FIRST}])
        old = self.engine.status()
        self.assertEqual(self.coach.scan(), "reviewed")
        self.assertEqual(self.coach.state()[0], THIRD)
        self.assertEqual(self.engine.status(), old)
        self.assertEqual(len(self.coach.pending_events()), 1)
        self.assertNotIn(("source", "automation/assistant.py", FIRST), self.api.calls)
        self.assertNotIn(("detail", SECOND), self.api.calls)
        self.assertNotIn(("detail", THIRD), self.api.calls)
        evidence = self.coach.evidence(TOPIC)
        self.assertIn("call:LinearRegression", evidence["markers"])
        self.assertIn("call:fit", evidence["markers"])
        self.assertNotIn("call:mean_absolute_error", evidence["markers"])
        report = topic_report(self.coach, TOPIC, "bn")
        self.assertIn("MAE ও residual plot", report)
        self.assertIn("mastery", report)
        self.assertIn("Gradient descent", report)
        self.assertFalse(self.engine.is_completed(TOPIC))
        self.assertEqual(self.coach.scan(), "current")
        self.assertEqual(len(self.coach.pending_events()), 1)

    def test_ast_ignores_comment_import_and_notebook_output(self):
        notebook = json.dumps({"cells": [
            {"cell_type":"markdown","source":"LinearRegression(); mean_absolute_error()"},
            {"cell_type":"code","source":["# mean_absolute_error()\n","from sklearn.linear_model import LinearRegression\n","print('fit()')"],
             "outputs":[{"text":"model.fit(X,y)"}]},
            {"cell_type":"code","source":["!echo Python\n","model.predict(X)\n"]},
        ]})
        marks, status = code_markers(LEGACY, notebook)
        self.assertEqual(status, "parsed")
        self.assertIn("call:predict", marks)
        self.assertNotIn("call:LinearRegression", marks)
        self.assertNotIn("call:mean_absolute_error", marks)
        self.assertNotIn("call:fit", marks)
        self.assertEqual(self.coach.topic_for_path(LEGACY), TOPIC)
        self.assertEqual(self.coach.topic_for_path("01-foundations/python/some.py"), "")
        self.assertIsNone(self.coach.topic_for_path("tests/test_practice.py"))

    def test_replace_delete_and_unmapped_evidence(self):
        self.api.push(FIRST, {CODE: SAMPLE, "01-foundations/python/misc.py": "print(1)"})
        self.assertEqual(self.coach.scan(), "reviewed")
        self.assertIn("unmapped", [event[2] for event in self.coach.pending_events()])
        self.api.push(SECOND, {CODE: "model = LinearRegression()"})
        self.coach.scan()
        self.assertNotIn("call:fit", self.coach.evidence(TOPIC)["markers"])
        self.api.push(THIRD, {CODE: None})
        self.coach.scan()
        self.assertFalse(self.coach.evidence(TOPIC)["files"])

    def test_notebook_output_only_change_not_new_code_evidence(self):
        def notebook(output):
            return json.dumps({"cells":[{"cell_type":"code","source":SAMPLE,"outputs":[{"text":output}]}]})
        self.api.push(FIRST,{LEGACY:notebook("first")})
        self.assertEqual(self.coach.scan(),"reviewed")
        self.coach.mark_reported([e[0] for e in self.coach.pending_events()])
        self.api.push(SECOND,{LEGACY:notebook("different output")})
        self.assertEqual(self.coach.scan(),"current")
        self.assertFalse(self.coach.pending_events())
        self.assertEqual(self.coach.state()[0],SECOND)

    def test_failure_does_not_advance_cursor_or_mark_missing(self):
        self.api.push(FIRST, {CODE: GitHubUnavailable("offline")})
        self.assertEqual(self.coach.scan(), "unavailable")
        self.assertEqual(self.coach.state()[0], BASE)
        self.assertFalse(self.coach.pending_events())
        self.api.files[(CODE,FIRST)] = SAMPLE
        self.assertEqual(self.coach.scan(), "reviewed")
        self.assertEqual(self.coach.state()[0], FIRST)

    def test_partial_commit_resumes_without_reprocessing_files(self):
        files = {f"practice/machine-learning/{TOPIC}/file-{i}.py": SAMPLE for i in range(MAX_FILES + 1)}
        self.api.push(FIRST, files)
        self.assertEqual(self.coach.scan(), "partial_history")
        self.assertEqual(self.coach.state()[0], BASE)
        self.assertEqual(len(self.coach.evidence(TOPIC)["files"]), MAX_FILES)
        self.assertEqual(self.coach.scan(), "reviewed")
        self.assertEqual(len(self.coach.evidence(TOPIC)["files"]), MAX_FILES + 1)
        self.assertEqual(self.coach.state()[0], FIRST)

    def test_history_gap_and_explicit_reset(self):
        self.api.rows = [row(FIRST)]
        self.assertEqual(self.coach.scan(), "history_gap")
        self.assertEqual(self.coach.state()[0], BASE)
        self.coach.reset_baseline()
        self.assertEqual(self.coach.scan(), "baseline")
        self.assertEqual(self.coach.state()[0], FIRST)
        self.assertFalse(self.coach.pending_events())

    def test_schedule_and_report_deduplication_after_restart(self):
        self.api.push(FIRST, {CODE: SAMPLE})
        start = self.engine.status()
        self.assertEqual(automatic_delivery(self.telegram,42,self.engine,self.prefs,self.db,"main",
                         now=self.t.replace(hour=7),coach=self.coach)["status"], "delivered")
        self.assertFalse(self.coach.pending_events())
        self.assertEqual(self.send(12)["status"], "delivered")
        before = len(self.telegram.messages)
        # Re-open persisted tracker; identical slot must not scan or resend.
        calls = len(self.api.calls)
        self.coach = GitHubCoach(self.engine,self.modules,self.api)
        self.assertEqual(self.send(12)["status"], "delivered")
        self.assertEqual(len(self.telegram.messages), before)
        self.assertEqual(len(self.api.calls), calls)
        self.assertEqual(self.send(17)["status"], "delivered")
        self.assertEqual(self.send(21)["status"], "delivered")
        self.assertEqual(self.send(2)["status"], "skipped")
        self.assertEqual(self.send(13)["status"], "skipped")
        self.assertEqual(self.send(12,30)["status"], "skipped")
        self.assertIn("skipped", send_evening(self.db,self.t.replace(hour=19),lambda:(self.telegram,42)))
        with sqlite3.connect(self.db) as conn:
            self.assertEqual({r[0] for r in conn.execute("SELECT day FROM telegram_day")}, {
                "2026-12-29","2026-12-29-coach-12","2026-12-29-coach-17","2026-12-29-coach-21",
            })
        self.assertEqual(self.engine.status(), start)
        joined = "\n".join(self.telegram.messages)
        self.assertIn("https://github.com/by-naim/AI-Engineering/commit/" + FIRST, joined)
        self.assertEqual(joined.count("https://github.com/by-naim/AI-Engineering/commit/" + FIRST),1)

    def test_push_watch_silent_idle_and_deduplicated_update(self):
        def watch(hour, minute=30):
            return watch_coach(self.telegram,42,self.engine,self.prefs,self.coach,self.db,
                               now=self.t.replace(hour=hour,minute=minute))
        self.assertEqual(watch(8,0)["status"],"quiet")
        self.assertFalse(self.telegram.messages)
        self.api.push(FIRST,{CODE:SAMPLE})
        self.assertEqual(watch(8,30)["status"],"delivered")
        self.assertEqual(len(self.telegram.messages),1)
        self.assertFalse(self.coach.pending_events())
        self.assertEqual(watch(8,45)["status"],"delivered")
        self.assertEqual(len(self.telegram.messages),1)
        self.assertEqual(watch(9,0)["status"],"quiet")
        self.assertEqual(watch(12,0)["status"],"skipped")
        self.assertEqual(watch(22,0)["status"],"skipped")
        self.assertEqual(self.coach.watch_message_count(self.t.date().isoformat()),1)
        self.assertIsNone(watch_slot(self.t.replace(hour=7,minute=0)))

    def test_push_watch_cap_keeps_overflow_for_scheduled_reminder(self):
        for i, sha in enumerate((FIRST,SECOND,THIRD,"e"*40)):
            self.api.push(sha,{CODE:SAMPLE + "\n# " + sha})
            result=watch_coach(self.telegram,42,self.engine,self.prefs,self.coach,self.db,
                               now=self.t.replace(hour=8+i,minute=30))
            self.assertEqual(result["status"],"delivered" if i<3 else "quiet")
        self.assertEqual(len(self.telegram.messages),3)
        self.assertTrue(self.coach.pending_events())
        self.assertEqual(self.send(12)["status"],"delivered")
        self.assertFalse(self.coach.pending_events())

    def test_pause_rest_snooze_and_gentle_prevent_github_checks(self):
        self.prefs.rest(self.t)
        self.assertEqual(self.send()["status"], "skipped")
        self.prefs.resume()
        self.prefs.snooze(self.t,"2h")
        self.assertEqual(self.send()["status"], "skipped")
        self.prefs.resume()
        self.engine.set_paused(True)
        self.assertEqual(self.send()["status"], "skipped")
        self.prefs.resume()
        self.prefs.set_mode("gentle","07:00")
        self.assertEqual(self.send()["status"], "skipped")
        self.prefs.set_mode("scheduled","07:00")
        self.prefs.set_coach(False)
        self.assertEqual(self.send()["status"], "skipped")
        self.assertFalse(self.api.calls)

    def test_polling_checks_queued_command_before_github(self):
        self.telegram.queued = [{"update_id": 42,"message":{"chat":{"id":42,"type":"private"},"from":{"id":42},"text":"/rest"}}]
        tracker = {}
        poll_step(self.telegram,42,self.bot,self.engine,self.prefs,self.db,"main",None,now=lambda:self.t,followup_attempted=tracker,coach=self.coach)
        self.assertEqual(len(self.telegram.messages),1)
        self.assertFalse(self.api.calls)
        self.prefs.resume()
        for _ in range(2):
            poll_step(self.telegram,42,self.bot,self.engine,self.prefs,self.db,"main",None,now=lambda:self.t,followup_attempted=tracker,coach=self.coach)
        self.assertEqual(tracker[12],self.t.date())
        self.assertEqual(len(self.telegram.messages),2)

    def test_topic_switch_and_explicit_completion(self):
        self.api.push(FIRST,{CODE:SAMPLE})
        self.coach.scan()
        result = self.bot.command("/goto","machine-learning-009")
        self.assertIn("Linear regression",result)
        self.assertIn("MAE ও residual plot",result)
        self.assertIn("Gradient descent",result)
        self.assertFalse(self.engine.is_completed(TOPIC))
        self.bot.command("/goto",TOPIC)
        self.assertIn("বাকি",self.bot.command("/checklist"))
        self.engine.confirm_practice()
        self.engine.confirm_assessment()
        self.assertIn("/next",self.bot.command("/checklist"))
        result=self.bot.command("/next")
        self.assertTrue(self.engine.is_completed(TOPIC))
        self.assertIn("Gradient descent",result)

    def test_transport_uses_fixed_repo_and_commit_ref(self):
        urls=[]
        content=b"model.fit(X,y)"
        def transport(url):
            urls.append(url)
            return content
        read=GitHubRead(raw_transport=transport)
        self.assertEqual(read.source("practice/space name.py",FIRST),("model.fit(X,y)","ok"))
        self.assertTrue(urls[0].startswith("https://api.github.com/repos/by-naim/AI-Engineering/contents/"))
        self.assertIn("space%20name.py",urls[0])
        self.assertIn("ref="+FIRST,urls[0])
        with self.assertRaises(GitHubUnavailable):
            read.source("../private",FIRST)


if __name__ == "__main__":
    unittest.main()
