# Optional Google Calendar study session

No jobs or integrations are installed by this adapter. Preview is the default
and does not use a Google account. From the repository root:

```sh
python -m automation.calendar_sync \
  --lesson curriculum/lessons/foundations-001.json \
  --mode standard --date 2030-01-02 --start-time 19:00 \
  --ref feat/personal-learning-assistant
```

Replace the example date with your intended local date. The default time zone
is `Asia/Dhaka`; use `--time-zone` with an IANA time zone name to override it.
The selected lesson's `estimated_minutes` sets the length in minutes for
`quick`, `standard`, or `deep` mode. Supply `--lesson-url` instead of `--ref`
to use a specific accessible lesson link. The repository does not receive
personal study event data.

Study blocks are optional and flexible, with no deadline or recurring rule.
Calendar default reminders are explicitly disabled for both new and updated
managed events. If you want one popup for a particular block, supply
`--reminder-minutes 10` (or set `reminder_minutes=10` in the adapter).
Omitting the option on a later sync removes the reminder from the updated
managed block. It does not change unrelated events or personal reminders.

On a rest day or during a pause, pass `--blocked` (or `blocked=True`).
It does not access Calendar at all. Any previously created event remains
unchanged, including an earlier explicitly opted-in reminder. Skip past
sessions rather than backfilling dates.

## Local OAuth setup for optional writes

1. In your own Google Cloud project, enable the
   [Google Calendar API](https://developers.google.com/workspace/calendar/api/quickstart/python).
2. Configure your project's OAuth consent screen and authorized test account
   if using testing mode. Create a Desktop app OAuth client and authorize the
   Google account that owns your destination calendar. Follow Google's
   [installed app OAuth instructions](https://developers.google.com/identity/protocols/oauth2/native-app)
   to obtain an access token for
   `https://www.googleapis.com/auth/calendar.events.owned`. This scope permits
   changes to events in calendars you own; the script further restricts which
   events it will change.
3. Place the short-lived **access** token in the environment variable
   `GOOGLE_CALENDAR_ACCESS_TOKEN` in your local process. Do not commit, paste
   into chat, put on the command line, or log credentials. The script neither
   exchanges nor refreshes tokens; use your local OAuth client to refresh an
   expired token. A client secret or refresh token is not an access token.
4. Run the preview first. To permit writes, repeat it with `--activate` and
   optionally specify `--calendar-id` for a calendar you own. The default is
   that OAuth account's primary calendar. An owned, dedicated study calendar
   is preferable if you use multiple learning integrations.

A successful run creates one private event without guests, leaves an identical
event unchanged, or moves/updates the existing managed upcoming session.
It checks both creator and organizer ownership, deterministic event ID, and
the private marker before writing to an existing event. It will not touch
unrelated, recurring, guest-bearing or running sessions, and refuses ambiguous
multiple matches. Updates use the event ETag to avoid overwriting concurrent
changes. No event is deleted. Keep scheduled invocations serialized: Google
Calendar supplies no transaction for listing and inserting different-date
events in one request. This adapter does not check free/busy or replay missed sessions. If an HTTP conflict persists, inspect the Calendar and choose
a future date rather than deleting or modifying unrelated events.

API references: [events listing](https://developers.google.com/workspace/calendar/api/v3/reference/events/list),
[event creation](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert),
[private extended properties](https://developers.google.com/workspace/calendar/api/guides/extended-properties),
and [conditional modification](https://developers.google.com/workspace/calendar/api/guides/version-resources).

Run the mocked tests with:
`python -m unittest discover -s tests -p test_calendar_sync.py`.

## Respect the assistant's learning preferences

Use the state-aware command for actual writes so rest, pause and snooze are
checked against the private progress database:

```sh
python -m automation.assistant calendar-preview --date YYYY-MM-DD --start-time HH:MM
python -m automation.assistant calendar-sync --date YYYY-MM-DD --start-time HH:MM --activate
```

The default Calendar block is silent. `--reminder-minutes 10` explicitly adds
a Calendar popup. An already enabled Calendar-native popup is not remotely
removed by Telegram commands; edit that block in Calendar or leave Calendar
silent and use Telegram's reminders instead.
