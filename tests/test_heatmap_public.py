"""Public heatmap opt-in, conservative attribution and data-minimization tests."""
from datetime import date, timedelta
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from dashboard import build


class PublicHeatmapTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.today = date(2026, 12, 20)
        self.write("curriculum/roadmap.json", json.dumps({"modules": [
            {"id": "foundations", "topics": [{}] * 3},
            {"id": "rag", "topics": [{}] * 2},
        ]}))
        self.config(False, None)

    def write(self, path, content):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def config(self, activity, completed):
        self.write("dashboard/public_config.json", json.dumps({
            "publish_github_activity": activity,
            "approved_module_completed": completed,
        }))

    def command(self, *args, **env):
        return subprocess.check_output(["git", "-C", str(self.root), *args],
                                       env=os.environ | env, stderr=subprocess.PIPE)

    def init(self):
        self.command("init", "-q")
        self.command("config", "user.name", "Naim")
        self.command("config", "user.email", "naim@example.invalid")

    def commit(self, message, **env):
        self.command("add", "-A")
        self.command("commit", "-qm", message, **({
            "GIT_AUTHOR_DATE": "2026-12-19T19:00:00+00:00",
            "GIT_COMMITTER_DATE": "2026-12-19T19:00:00+00:00",
        } | env))
        return self.command("rev-parse", "HEAD").decode().strip()

    def test_default_build_reads_no_git_and_discloses_no_user_counts(self):
        with patch.object(build, "public_commit_counts", side_effect=AssertionError):
            data = build.build_data(self.root, self.today)
        self.assertEqual(data["timezone"], "Asia/Dhaka")
        self.assertFalse(data["sharing_enabled"])
        self.assertEqual(len(data["days"]), 365)
        self.assertEqual(data["days"][0]["date"], str(self.today - timedelta(days=364)))
        self.assertEqual(data["days"][-1]["date"], str(self.today))
        self.assertEqual(sum(d["count"] for d in data["days"]), 0)
        self.assertTrue(all(m["completed"] is None for m in data["modules"]))
        svg = build.render_svg(data)
        ET.fromstring(svg)
        self.assertIn("Activity counts are not shared", svg)
        self.assertNotIn("0 qualifying commits", svg)
        self.assertEqual(svg.count('<rect class="l0"'), 365)

    def test_manual_aggregate_is_separate_from_commit_approval(self):
        self.config(False, {"foundations": 1, "rag": 2})
        data = build.build_data(self.root, self.today)
        self.assertFalse(data["sharing_enabled"])
        self.assertEqual([m["completed"] for m in data["modules"]], [1, 2])
        for unsafe in ({"foundations": True, "rag": 2}, {"foundations": 2, "rag": 3},
                       {"foundations": 1}, {"foundations": 1, "rag": "2"}):
            self.config(False, unsafe)
            with self.assertRaises(ValueError):
                build.build_data(self.root, self.today)

    def test_counts_verified_exercise_edits_and_real_notebook_source_only(self):
        self.init()
        self.config(True, None)
        self.write("practice/demo.py", "print(1)\n")
        one = self.commit("Implement a small exercise")
        self.write("docs/curriculum/demo.md", "generated page")
        self.write("practice/example.csv", "a,b")
        self.write("dashboard/site/file.js", "console.log(1);")
        self.commit("Refresh reference material")
        self.write("practice/gen.py", "# Automatically generated. Do not edit.\nprint(8)")
        self.commit("Update generated sample")
        self.write("practice/demo.py", "print(2)\n")
        self.commit("Automated update", GIT_AUTHOR_NAME="actions[bot]")
        self.write("practice/demo.py", "print(3)\n")
        self.commit("Improve exercise", GIT_AUTHOR_NAME="Different GitHub User")
        self.write("practice/demo.py", "print(3)\r\n\n")
        self.commit("Normalize newlines")

        def notebook(code, result):
            return json.dumps({"cells": [{
                "cell_type": "code", "source": [code], "outputs": [{"text": result}],
                "metadata": {}, "execution_count": 1,
            }]})

        self.write("02-machine-learning/k/test.ipynb", notebook("x=2", "2"))
        two = self.commit("Train a small model", GIT_AUTHOR_DATE="2026-12-19T17:59:59+00:00")
        self.write("02-machine-learning/k/test.ipynb", notebook("x=2", "3"))
        self.commit("Save notebook output")
        self.write("02-machine-learning/k/test.ipynb", notebook("x=3", "3"))
        three = self.commit("Update model feature", GIT_AUTHOR_DATE="2026-12-20T00:00:00+06:00")
        self.write("notes/old.md", "Worked example")
        self.commit("Review example", GIT_AUTHOR_DATE="2025-12-20T23:59:59+06:00")
        with patch.object(build, "github_owner_commit", side_effect=lambda sha: sha in {one, two, three}) as lookup:
            data = build.build_data(self.root, self.today)
        self.assertEqual(lookup.call_count, 4)  # includes unattributed candidate, excludes automation/output
        self.assertEqual(data["days"][-2]["count"], 1)
        self.assertEqual(data["days"][-1]["count"], 2)
        self.assertEqual(sum(d["count"] for d in data["days"]), 3)
        serialized = json.dumps(data) + build.render_svg(data)
        self.assertNotIn(one, serialized)
        self.assertNotIn("example.invalid", serialized)
        self.assertNotIn("Train a small model", serialized)

    def test_github_attribution_rejects_other_owner_and_bots(self):
        sha = "c" * 40
        author = {"login": "by-naim", "type": "User"}
        commit = {"sha": sha, "author": author, "committer": {"login": "web-flow"}}
        for expected, changes in (
            (True, {}),
            (False, {"author": {"login": "other-name", "type": "User"}}),
            (False, {"committer": {"login": "github-actions", "type": "Bot"}}),
            (False, {"author": None}),
            (False, {"sha": "e" * 40}),
        ):
            with self.subTest(changes=changes), patch.object(build, "urlopen") as urlopen:
                urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(commit | changes)
                self.assertEqual(build.github_owner_commit(sha), expected)
                args, _ = urlopen.call_args
                self.assertEqual(args[0].full_url, build.API + sha)


if __name__ == "__main__":
    unittest.main()
