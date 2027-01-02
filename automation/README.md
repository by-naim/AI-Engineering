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

Regenerate the 186 lesson pages and 11 indexes with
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

# Interactive commands and explicitly enabled scheduled learning
python -m automation.assistant poll
```

The default is **On Demand**. Even when polling is running, automatic
delivery is off until you explicitly set a mode in your private Telegram chat:

| Telegram command | Behavior |
| --- | --- |
| `/settings demand` | No automatic notifications. Use `/today` whenever you want. |
| `/settings gentle HH:MM` | At most one short reminder about your current topic that local day. |
| `/settings scheduled HH:MM` | One full lesson per day; the personal 07:00 setting can include the coach below. |
| `/settings coach on\|off` | Toggle the extra learning check-ins and automatic public GitHub practice inspection. |

Times are in Asia/Dhaka. In this learner's existing `/settings scheduled 07:00`
mode, the enabled coach uses four **logical notification windows**:
07:00 (full lesson), 12:00 (small coding prompt), 17:00 (minimum checklist),
21:00 (reflection, relevant gaps and optional revision). This is a 5/5/4-hour
daytime cadence with an overnight break. A long message may be split by
Telegram's size limit. Each window lasts 30 minutes; missed reminders are never
backfilled. An already-delivered morning lesson or follow-up is not resent.
The 19:00 legacy hook is suppressed when the coach is on; disabling the coach
restores the previous 07:00 lesson and optional legacy 19:00 hook. Other
notification modes and times do not start GitHub checks.
One runtime with a private persistent disk is required. `/rest` silences the current local day, `/snooze 2h` silences a
bounded interval, `/pause` silences indefinitely, and `/resume` clears
suppression without changing the active topic, quiz, or chosen mode.
`/today` still works while reminders are suppressed. A queued pause, rest,
snooze or mode change is processed before a post-restart send.

`deliver` shares the delivery ledger with the polling process; an identical
same-date retry will not resend confirmed parts. If the server outcome is
uncertain, inspect the Telegram DM rather than deleting the ledger and
resending. GitHub Actions runners are ephemeral; don't use them as the
progress store or polling host. First choice: local Linux polling. For a
24/7 service, use one always-on host with a private persistent disk and a process
manager. A webhook would require a secured public HTTPS endpoint and a
persistent store; webhook hosting is not implemented. A free host that sleeps
or erases its disk is unsuitable for reliable delivery, and no hosting was purchased.

## First live check (after merging to main)

Use Python 3.12 or newer and a foreground terminal; no packages to install.
Start from the cloned repository's `main` branch. Configure the token and
your private numeric chat ID in the same local Bash shell, with echo disabled:

```bash
read -rsp 'Telegram bot token: ' TELEGRAM_BOT_TOKEN && printf '\n'
read -rsp 'Your private Telegram chat ID: ' TELEGRAM_CHAT_ID && printf '\n'
export TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID
python3 -m automation.assistant poll
```

Never paste those values into any chat or GitHub. Keep this terminal running
and your computer awake and online for bot responses. With the process
stopped, it cannot answer; the database remains intact. Press Ctrl+C to stop.
Send `/today` to the bot from your authorized DM and check that it shows the
current lesson. This smoke test does not send reminders or mark work complete.
If a different poller or webhook is already active, stop it before retrying.

## বাংলা ও English interface

The Telegram interface defaults to বাংলা. Use `/language bn` or
`/language en`. The selection is saved privately in SQLite, separately from
progress, quiz attempts and notification settings. All command names,
lesson titles, video titles, links, exercises and interview questions stay
in English. Assessment feedback uses authored Bengali text where available,
otherwise existing English explanations or clearly labeled self-assessment.

The Telegram command menu can be refreshed using
`python3 -m automation.assistant register-commands` in the worker's
existing authenticated environment. This updates Telegram's command menu
(the same menu exposed via BotFather) with a Bengali fallback and explicit
`bn` and `en` locales. It sends no chat messages and does not change the
learner's in-bot language. Telegram clients choose their native command menu
using their own interface locale.

For a deployment that already has the optional 19:00 Asia/Dhaka follow-up
hook, it may continue invoking
`python3 -m automation.evening_followup --db /data/storage/progress.sqlite3`.
When the coach is enabled, that invocation is a safe no-op; otherwise it
preserves the existing date-and-slot ledger and low-pressure rotating prompts.
The new 12:00, 17:00 and 21:00 check-ins are handled by the existing polling
worker, not new cron jobs. Do not start a second worker. After merging, update
the deployed checkout and restart the **same** worker with the existing secret
environment and SQLite path. Verify its scheduled 07:00 mode and coach setting
through /settings.

## GitHub practice evidence and topic coaching

The tracker only reads the public default-branch history of
`by-naim/AI-Engineering` (`main`). The initial cursor is the verified repository
head at the time of the learner's request (commit `570852023c2aad53aadd0f23d494a523d15e1010`).
Subsequent learner-account-linked, non-merge commits are inspected in order;
repository metadata, README, automation, tests and curriculum edits do not
count as practice. The bot cannot establish who typed code or prove mastery,
and it does not execute any committed code, inspect credentials, or access
other repositories. It only reads bounded Python source and notebook code cells,
ignoring markdown, cell outputs and comments. Subsequent output-only notebook edits are deduplicated using a source fingerprint. It saves recognized static
indicators, paths, commit IDs review-observation dates and status in the private SQLite database.

For reliable topic matching, save code under
`practice/MODULE/TOPIC_ID/`, for example
`practice/machine-learning/machine-learning-008/linear.py` or an `.ipynb`.
Known existing named practice folders (including linear-regression, logistic-regression
and knn) are supported; ambiguous paths are reported as unmapped rather than
attributed to the active topic. Notebook source over 3 MiB or unsupported,
invalid and unparseable source cannot establish indicators; clearing large
notebook outputs or committing a small Python script helps. The tracker
reports observed indicators and **not-yet-observed** indicators, not verified
correctness, execution results, or a score. Each of the 41 ML lessons has an
authored minimum static checklist and related-topic recommendations; selected
foundation, DL and CV lessons also have specialized checklists. Other topics
use existing curriculum tasks and acceptance criteria, not invented checks.

Each scheduled window checks for new commits, then combines new practice
evidence into the existing reminder. Between regular reminders, the same worker
checks at most once per 30-minute window from 07:30 until 21:00. Idle checks
only read the branch head and are silent; actual practice changes may yield a
separate grouped evidence update (maximum three standalone updates per local
day; overflow remains queued for regular reminders). No overnight polling,
catch-up notifications or one-message-per-commit spam.
Commits on other branches or not linked to the learner's GitHub login are not
automatically counted. The tracker reads at most 100 recent commits and
processes at most four commits per check, with up to 12 source files per check
(larger source batches resume during the next check). If history was
rewritten or the cursor is not within 100 commits, or an individual commit
contains 300 or more changed files, the tracker explicitly reports an incomplete
review instead of silently advancing. A temporary API error in an idle check remains silent and leaves the cursor
and previously inspected evidence available for a future retry. No external AI
service, API token or paid infrastructure is required.

- `/tracking` shows the status and queued evidence; `/tracking check` explicitly
  requests an immediate read-only scan. `/tracking reset` explicitly initializes
  a new cursor on the next scan and skips the intervening unreviewed history;
  existing static evidence and learner progress remain.
- `/progress` and `/report` distinguish observed GitHub practice files and the last seven days of observed practice commits from learner-confirmed completion.
- `/checklist [TOPIC_ID]` shows the evidence, minimum practice, lesson task,
  acceptance criterion, related lessons and actual gate status.
- When switching via /goto, /back, /return or /defer, the previous incomplete
  lesson's minimum checks and related topics are shown; on Tuesday and Friday
  evenings the latest unfinished previous topic can be recalled again.
- At least practice confirmation and the existing assessment gate are required
  before the bot suggests /next. Completion remains learner-confirmed; it is
  never inferred from commits or an AI-generated score, and switching topics
  never automatically completes prior work.
- Pause/rest/snooze or coach off suppresses automated GitHub checks and follow-ups.
  Explicit /tracking check is available on demand. Persisted slot snapshots and
  the existing Telegram delivery ledger deduplicate messages across restarts.

Every Machine Learning lesson includes a separately sourced optional video
reference in addition to its existing primary resource. StatQuest is retained
as an optional conceptual alternative where available, never a requirement.
The new references use publicly indexed title/channel/description evidence;
playback, exact duration and spoken language were not independently tested.
Current official documentation remains authoritative for APIs.

## 2027 application engineering additions

The existing 175 lesson IDs, relative order, learning resources and assessments
are unchanged. The eleven additions cover Git, Linux/venv, HTTP, FastAPI,
pytest, LLM APIs, LangChain agents, MCP, Docker, CI/CD and LLM observability.
See [the 2027 skill map](../docs/engineering-roadmap-2027.md) for the recommended
optional bridge sequence and exact topic IDs.

Use `/search FastAPI`, `/goto foundations-014`, and `/checklist foundations-014`.
A one-time SQLite migration preserves the old implicit active topic if a newly
added lesson would otherwise displace it; explicitly selected topics, progress,
assessments, revisions, history and settings are unchanged. A fresh database
uses the full updated order. The tracker recognizes canonical Python/notebook
paths for the new lessons and authored related topics. Git, shell, Docker and
CI YAML are manual evidence; the tracker does not execute or inspect those
artifacts, and Python indicators never establish deployment or mastery.

## Direct topic navigation

- `/topics` lists all ten modules with completed/total counts and the module command.
- `/topics ml` lists all 41 Machine Learning topics, IDs and actual completion status.
  Other aliases include `dl`, `cv`, and `python`; full module IDs also work.
- `/search linear regression` finds curriculum matches by case-insensitive title,
  topic ID or module name. It does not change progress or the active lesson.
- `/goto machine-learning-008` makes Linear regression the current topic, without
  completing earlier or skipped topics. `/today`, resources, practice and quiz now
  refer to the selected topic. Selecting a completed topic opens it for review;
  practice/assessment confirmation and `/next` cannot overwrite its old record.
- `/back` returns to the previous active topic through private persistent navigation
  history (up to 200 selections). It neither records study nor completes a lesson.
  After mastery-confirmed `/next` from a directly selected unfinished topic, the
  next unfinished, non-deferred topic later in curriculum order becomes active;
  if none remains later, the regular unfinished-topic fallback applies.
- Saved quizzes remain associated with their original topic across jumps and
  restarts. No new automatic notification, Calendar event, or completion is created
  by navigation. The current topic is used by the existing reminder preferences.
- `/heatmap` remains private; `/heatmap log [TOPIC]` explicitly records genuine study.

## Study workflow

1. Use /today, choose /mode quick, standard, or deep, and do the exercise.
2. Use /quiz, then reply directly with your answer (e.g. B for multiple choice,
   or your own explanation for open questions). /answer ANSWER still works,
   including multi-line answers. The next question appears automatically.
   /hint shows guidance and the current question; invalid answers do not advance.
   /quiz pause leaves the attempt saved, and /quiz resumes without resetting.
   A worker restart or an unrelated command disarms plain replies; use /quiz
   or /answer to safely resume the saved question. Objective questions are
   graded only after submission. Free text is not stored and is self-assessed,
   never scored by a model.
3. After reviewing your answers and running your work, use /assessed yes and
   /practiced. Optionally add a real GitHub commit URL to /practiced; the
   assistant validates its format but doesn't claim to have verified its content.
4. /next (or /done) advances only with both confirmations and at least 80% on lessons
   with objective questions. If blocked, /next lists the exact unmet gates and shows
   the pending question when available. Use /defer to set a topic aside without
   marking it complete. Most existing lessons have qualitative questions,
   so they use self-assessment; the first lesson has a real scored example.
5. /defer sets the current topic aside without a deadline. /return or
   /return TOPIC picks it up where you left off; /return list shows the choices.
   /settings intention 3 sets an optional weekly intention of three study
   sessions, not a minimum or a schedule. /settings intention off clears it.
6. /revision offers up to three related reviews and prioritizes weak concepts;
   /postpone TOPIC [DAYS] sets one aside. Use /revisit TOPIC and
   /revise TOPIC pass|retry to record recall practice. Optional hints enabled
   by /settings revisions on fit inside the one daily message; there are no
   separate revision alerts. /report summarizes progress without streaks,
   overdue counts, or penalties.

Progress is stored under `${XDG_STATE_HOME:-$HOME/.local/state}/ai-engineering/`
in `progress.sqlite3` (or at an explicit `--db` path outside the repository).
New database files are owner-only on Linux. Paths inside a checkout and
existing files readable by another user are rejected. Keep backups private too. To back up, stop all assistant processes and copy the SQLite
file to private storage, or use Python's sqlite3 Connection.backup method
for a consistent online copy. Restore while stopped, using the same
`--db` path, keep permissions owner-only, then run `progress` to verify.
The database stores progress, a private delivery ledger and the polling
offset. The current quiz position and selected objective choices persist;
free-text responses are never stored. /quiz reset starts a new attempt.

## Calendar

Run `python -m automation.assistant calendar-preview --date YYYY-MM-DD --start-time HH:MM`
to preview the current topic and learning mode without signing in or creating
an event. To permit writes later, see [Google Calendar setup](CALENDAR.md).
The opt-in adapter reconciles at most one upcoming study block, silent by
default. The state-aware CLI refuses writes during rest, pause or snooze.
No recurring sync, automatic backfill, or automatic theme assignment runs.
Explicitly enabled Google popups on an already-created block are owned by
Google Calendar; mute them there if you later pause. Keep blocks silent to
manage reminders entirely in Telegram.
