# Personal AI Engineering assistant

The curriculum JSON is the source of truth. Generated lesson pages are lessons
to study, not proof of progress. This Python 3.12+ assistant has no paid API or
third-party Python dependency. Features on this branch have offline/mocked
tests; nothing is deployed or scheduled by this branch.

## Start without Telegram or Google

From the repository root:

```sh
python -m automation.lessons --check
python -m unittest discover -s tests -v
python -m automation.assistant preview
python -m automation.assistant report
```

Regenerate the 175 lesson pages and 11 indexes with
`python -m automation.lessons`. The generated tree can be used by MkDocs later.
The generator preserves practice notebooks. A missing formal prerequisite or
math note is shown as missing, not filled in by invention.

## Telegram

The existing GitHub repository secrets are not copied, printed, or accessed
by the local app. The existing **Telegram connection test** Actions workflow
uses them for its separate smoke test. For the persistent local runtime, set
the same `TELEGRAM_BOT_TOKEN` and positive numeric private `TELEGRAM_CHAT_ID`
as environment variables via a local secret manager or private service
configuration. Do not paste either in chat, commit them, or echo them into
CI logs. Only one Telegram DM/user is allowed. Send /start to the existing
bot if it has never opened your DM. Do not run another process that consumes
updates from this Telegram bot at the same time (polling and webhooks conflict).

```sh
# Explicit one-off send of the current lesson to your configured private DM
python -m automation.assistant deliver

# Interactive commands only; does not schedule outbound delivery
python -m automation.assistant poll
```

To enable daily delivery **after choosing your preferred time**, run
`python -m automation.assistant poll --delivery-time HH:MM` with that
Asia/Dhaka time. Use one long-running process and persistent disk. If
the device sleeps, messages won't go out until it resumes; a previous day
is not replayed. Stop the process to disable delivery. /pause preserves the
current topic and prevents scheduled sending; /resume continues from it.

`deliver` shares the delivery ledger with the polling process; an identical
same-date retry will not resend confirmed parts. If the server outcome is
uncertain, inspect the Telegram DM rather than deleting the ledger and
resending. GitHub Actions runners are ephemeral; don't use them as the
progress store or polling host. First choice: local Linux polling. For a
24/7 service, use one always-on host with a private persistent disk and a process
manager. A webhook would require a secured public HTTPS endpoint and a
persistent store; webhook hosting is not implemented. A free host that sleeps
or erases its disk is unsuitable for reliable delivery, and no hosting was purchased.

## Study workflow

1. Use /today, choose /mode quick, standard, or deep, and do the exercise.
2. Use /quiz, /hint, and /answer. Objective questions are graded only after
   submission. Free text and code are self-assessed, never scored by a model.
3. After reviewing your answers and running your work, use /assessed yes and
   /practiced. Optionally add a real GitHub commit URL to /practiced; the
   assistant validates its format but doesn't claim to have verified its content.
4. /done advances only with both confirmations and at least 80% on lessons
   with objective questions. Most existing lessons have qualitative questions,
   so they use self-assessment; the first lesson has a real scored example.
5. /revision, /revisit TOPIC, /revise TOPIC pass|retry, and /report support
   recall and review without watching the video again. Reviews are batched; no
   automatic revision alerts or weekly reports are scheduled.

Progress is stored under `${XDG_STATE_HOME:-$HOME/.local/state}/ai-engineering/`
in `progress.sqlite3` (or at an explicit `--db` path outside the repository).
New database files are owner-only on Linux; keep backups and existing files
private too. To back up, stop all assistant processes and copy the SQLite
file to private storage, or use Python's sqlite3 Connection.backup method
for a consistent online copy. Restore while stopped, using the same
`--db` path, keep permissions owner-only, then run `progress` to verify.
The database stores progress, a private delivery ledger and the polling
offset; unfinished chat quiz responses are discarded on restart.

## Calendar

Run `python -m automation.assistant calendar-preview --date YYYY-MM-DD --start-time HH:MM`
to preview the current topic and learning mode without signing in or creating
an event. To permit writes later, see [Google Calendar setup](CALENDAR.md).
The opt-in adapter reconciles a single upcoming managed event. No job syncs it
automatically; leaving it disabled is the default. It does not recreate the
old fixed course schedule.
