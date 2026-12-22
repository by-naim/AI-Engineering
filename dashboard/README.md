# Learning activity dashboard

The heatmap covers the most recent 365 calendar dates, including today, in
**Asia/Dhaka**. Its colors show recorded activity, not a goal. A light cell
doesn't mean a missed assignment. The dashboard has no streaks, penalties, or
required daily targets.

## What stays private

Use `/heatmap` in the existing authorized Telegram DM for your private day
grid and module completion counts. Use `/heatmap log` after studying the active
topic or `/heatmap log TOPIC` for another topic. Accepted practice, valid
assessments, recorded revisions and topic completion count automatically.
The same topic and kind count once per day. Opening a lesson, getting a
reminder, or displaying the heatmap does not count. This command never
publishes progress or changes notifications.
The public build cannot read private learning history and does not send anything
to Telegram.

There is no SQLite export, no synchronization of chat IDs or tokens, and no
public upload of notebook contents. Keep the assistant's state outside the repo.

## What can be shared

Public sharing is **off by default** in `dashboard/public_config.json`. Only
change these settings after explicitly deciding to make the selected aggregate
data public:

- `publish_github_activity`: Show daily counts based on genuine coursework
  changes on the default branch. Credit goes to qualifying commits attributed to
  the owner, not bots, merge commits, generated lessons, infrastructure work, or
  changes to datasets and generated files. A commit count is evidence of coding,
  not proof that a curriculum topic was completed.
- `approved_module_completed`: Optionally provide **only** explicitly approved
  module completion counts as a module-id-to-integer map. Leave it `null` to
  withhold completion counts. Enter this snapshot by hand; no private database
  should ever be copied, queried, or referenced by the public build.

The published site contains day/count pairs and the selected module aggregates,
not commit identifiers or subjects, individual events, or account identifiers.
A public snapshot can be copied by other people; turning sharing off later
can't retract copies or prior public Git commits.

## Preview and deploy

From the repository root:

```sh
out="$(mktemp -d)"
python dashboard/build.py --output "$out"
cp dashboard/site/{index.html,style.css,app.js} "$out/"
python -m http.server 8000 --bind 127.0.0.1 --directory "$out"
```

Visit `http://127.0.0.1:8000`. For deployment, use **Settings → Pages → Build and
deployment → Source → GitHub Actions**. On the default branch, **Learning
Dashboard** builds on pushes and approximately daily at 07:23 Bangladesh time
(GitHub may delay scheduled runs). It can also be run manually. Pull requests
validate but cannot publish. A deploy uploads only the static site assets and
the two generated aggregate files, not the repository checkout. The README
loads the SVG from the Pages site once deployment succeeds. No bot token,
Telegram runtime, paid service or self-committing workflow is required.
