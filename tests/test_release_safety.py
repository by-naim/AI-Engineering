from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from automation.assistant import OFFSET_LIFETIME, poll_step, take_update
from automation.bot import Bot
from automation.curriculum import ROOT
from automation.engine import Engine, private_database_path
from automation.lessons import load_modules
from automation.notifications import DHAKA, Preferences


class ReleaseSafetyTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def test_db_refuses_repo_paths_even_with_non_database_extension(self):
        with self.assertRaisesRegex(ValueError, "outside Git repositories"):
            private_database_path(ROOT / "progress.txt")
        other = self.dir / "another-checkout"
        git = other / ".git"
        git.mkdir(parents=True)
        (git / "HEAD").write_text("ref: refs/heads/main\n")
        with self.assertRaisesRegex(ValueError, "outside Git repositories"):
            private_database_path(other / "progress.txt")
        self.assertFalse((other / "progress.txt").exists())

    def test_db_refuses_existing_shared_file_and_symlink(self):
        file = self.dir / "study.sqlite3"
        file.touch(mode=0o644)
        file.chmod(0o644)
        with self.assertRaisesRegex(ValueError, "owner-only"):
            private_database_path(file)
        file.chmod(0o600)
        self.assertEqual(private_database_path(file), file.resolve())
        link = file.with_name("linked.sqlite3")
        link.symlink_to(file)
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            private_database_path(link)

    def test_stale_offset_does_not_drop_new_lower_update_id(self):
        db = self.dir / "offset.db"
        self.assertTrue(take_update(db, 2000, timestamp=100))
        self.assertFalse(take_update(db, 2000, timestamp=101))
        self.assertEqual(take_update(db, None, timestamp=OFFSET_LIFETIME + 99), 2001)
        self.assertIsNone(take_update(db, None, timestamp=OFFSET_LIFETIME + 100))
        self.assertTrue(take_update(db, 42, timestamp=OFFSET_LIFETIME + 101))
        self.assertEqual(take_update(db, None, timestamp=OFFSET_LIFETIME + 102), 43)

    def test_queued_rest_blocks_delivery_on_restart(self):
        now = lambda: datetime(2027, 1, 2, 19, 1, tzinfo=DHAKA)
        modules = load_modules()
        engine = Engine(self.dir / "study.sqlite3", modules)
        prefs = Preferences(engine)
        prefs.set_language("en")
        prefs.set_mode("scheduled", "19:00")
        authorized = {"update_id": 52, "message": {"chat": {"id": 42, "type": "private"},
                                                   "from": {"id": 42}, "text": "/rest"}}

        class Telegram:
            sent = []
            def updates(self, *, offset, timeout):
                return [authorized] if offset is None else []

            def send(self, chat, message):
                self.sent.append(message)
                return len(self.sent)

        telegram = Telegram()
        bot = Bot(engine, modules, 42, "main", preferences=prefs, now=now)
        result = poll_step(telegram, 42, bot, engine, prefs, engine.path, "main", None, now=now)
        self.assertIsNone(result)
        self.assertEqual(len(telegram.sent), 1)
        self.assertIn("Rest day set", telegram.sent[0])
        self.assertTrue(prefs.blocked(now()))

    def test_deferred_only_topics_never_report_all_complete(self):
        modules = [(name, rows[:1]) for name, rows in load_modules()[:1]]
        engine = Engine(self.dir / "deferred.sqlite3", modules)
        bot = Bot(engine, modules, 42, "main")
        bot.preferences.set_language("en")
        bot.command("/defer")
        self.assertIn("/return", bot.command("/today"))
        self.assertIn("/return", bot.command("/progress"))
        self.assertIn("topics set aside", bot.command("/report"))
