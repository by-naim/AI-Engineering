"""Opt-in adapter for a single, private study session in an owned Google calendar."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from automation.lessons import MODE_LABELS, lesson_url

BASE = "https://www.googleapis.com/calendar/v3"
NAMESPACE = "by-naim-ai-engineering-study-v1"
MARKER = "aiEngineeringStudy"
ORIGINAL_SLOT = "aiEngineeringOriginalSlot"


class CalendarSafetyError(RuntimeError):
    """The calendar state cannot be reconciled without touching unowned events."""


class CalendarHTTPError(RuntimeError):
    def __init__(self, status):
        self.status = status
        super().__init__(f"Google Calendar request failed with HTTP {status}")


def google_transport(access_token):
    """Create a transport that sends requests only to the fixed Google API host."""
    if not access_token:
        raise ValueError("Set GOOGLE_CALENDAR_ACCESS_TOKEN before activating Calendar writes")

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None  # Never forward authorization to a redirected URL.

    opener = build_opener(NoRedirect())

    def request(method, path, *, params=None, body=None, headers=None):
        if not path.startswith("/calendars/"):
            raise ValueError("Unexpected Calendar API path")
        endpoint = BASE + path
        if params:
            endpoint += "?" + urlencode(params)
        req = Request(
            endpoint, data=None if body is None else json.dumps(body).encode(),
            headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json",
                     **(headers or {})}, method=method,
        )
        try:
            with opener.open(req, timeout=20) as response:
                return json.load(response)
        except HTTPError as exc:
            raise CalendarHTTPError(exc.code) from None
    return request


def event_id(slot):
    """Google's event ID permits digits and lowercase a-v, including hex."""
    return "aistudy" + hashlib.sha256(f"{NAMESPACE}:{slot}".encode()).hexdigest()[:32]


def preview_event(lesson, *, mode, date, start_time, lesson_link, time_zone="Asia/Dhaka",
                  reminder_minutes=None):
    """Build the candidate event without accessing Calendar or releasing an invite."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date) or not re.fullmatch(r"\d{2}:\d{2}", start_time):
        raise ValueError("Use date YYYY-MM-DD and time HH:MM")
    if mode not in MODE_LABELS:
        raise ValueError("Unknown study mode")
    if urlsplit(lesson_link).scheme != "https" or not urlsplit(lesson_link).netloc:
        raise ValueError("Provide a valid HTTPS lesson link")
    duration = lesson["estimated_minutes"][mode]
    if type(duration) is not int or not 0 < duration <= 24 * 60:
        raise ValueError("Study duration must be 1 to 1440 minutes")
    if reminder_minutes is not None and (type(reminder_minutes) is not int
                                         or not 0 <= reminder_minutes <= 40320):
        raise ValueError("Reminder offset must be 0 to 40320 minutes")
    reminders = {"useDefault": False, "overrides": []}
    if reminder_minutes is not None:
        reminders["overrides"] = [{"method": "popup", "minutes": reminder_minutes}]
    wall = datetime.fromisoformat(f"{date}T{start_time}")
    zone = ZoneInfo(time_zone)
    start = wall.replace(tzinfo=zone)
    if start.utcoffset() != start.replace(fold=1).utcoffset():
        raise ValueError("Local study time is ambiguous or nonexistent in this time zone")
    end = (start.astimezone(timezone.utc) + timedelta(minutes=duration)).astimezone(zone)
    notes = ["Move or skip this optional block whenever needed.",
             f"{lesson['topic_id']} · {MODE_LABELS[mode]} · {duration} min", lesson_link]
    if lesson.get("objectives"):
        notes.extend(["", "Objectives:", *("- " + item for item in lesson["objectives"])])
    resources = lesson.get("resources", {})
    candidates = [resources.get("primary_video"), *resources.get("readings", [])[:2]]
    if any(candidates):
        notes.extend(["", "Resources:", *(
            f"{item['title']}: {item['url']}" for item in candidates if item and item.get("url")
        )])
    return {
        "id": event_id(date),
        "summary": f"Optional AI Engineering study: {lesson['title']}",
        "description": "\n".join(notes),
        "start": {"dateTime": start.isoformat(), "timeZone": time_zone},
        "end": {"dateTime": end.isoformat(), "timeZone": time_zone},
        "visibility": "private",
        "reminders": reminders,
        "extendedProperties": {"private": {MARKER: NAMESPACE, ORIGINAL_SLOT: date}},
    }


def _owned(event):
    private = event.get("extendedProperties", {}).get("private", {})
    slot = private.get(ORIGINAL_SLOT, "")
    return (
        private.get(MARKER) == NAMESPACE and re.fullmatch(r"\d{4}-\d{2}-\d{2}", slot)
        and event.get("id") == event_id(slot) and event.get("creator", {}).get("self") is True
        and event.get("organizer", {}).get("self") is True
        and event.get("status") == "confirmed" and event.get("eventType", "default") == "default"
        and not any(event.get(k) for k in ("recurringEventId", "recurrence", "attendees",
                                           "conferenceData", "attachments"))
    )


def _instant(event, key):
    try:
        dt = datetime.fromisoformat(event[key]["dateTime"].replace("Z", "+00:00"))
        if dt.tzinfo is None:
            raise ValueError("Expected an offset")
        return dt
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise CalendarSafetyError("Managed event has an invalid date/time") from exc


def _reconcile(transport, path, current, desired, now):
    if not _owned(current):
        raise CalendarSafetyError("Refusing to mutate an event without matching ownership, ID and marker")
    if _instant(current, "start") <= now:
        raise CalendarSafetyError("Refusing to change a study session already started")
    fields = ("summary", "description", "visibility")
    time_fields = ("start", "end")
    current_reminders = current.get("reminders") or {}
    reminders_match = (current_reminders.get("useDefault") is False
                       and current_reminders.get("overrides", []) == desired["reminders"]["overrides"])
    if (reminders_match and all(current.get(k) == desired[k] for k in fields)
            and all(_instant(current, k) == _instant(desired, k)
                    and current[k].get("timeZone") == desired[k]["timeZone"] for k in time_fields)):
        return {"action": "unchanged", "event": current}
    if not current.get("etag"):
        raise CalendarSafetyError("Refusing to update without an event ETag")
    patch = {k: desired[k] for k in (*fields, *time_fields, "reminders")}
    event = transport(
        "PATCH", f"{path}/{quote(current['id'], safe='')}", params={"sendUpdates": "none"},
        body=patch, headers={"If-Match": current["etag"]},
    )
    return {"action": "updated", "event": event}


def sync_event(lesson, *, mode, date, start_time, lesson_link, time_zone="Asia/Dhaka",
               activate=False, calendar_id="primary", transport=None, now=None, blocked=False,
               reminder_minutes=None):
    """Preview by default. If activated, create or move one owned upcoming session."""
    if type(blocked) is not bool:
        raise ValueError("Blocked must be a boolean")
    if blocked:
        return {"action": "blocked", "event": None}
    desired = preview_event(lesson, mode=mode, date=date, start_time=start_time,
                            lesson_link=lesson_link, time_zone=time_zone, reminder_minutes=reminder_minutes)
    if activate is not True:
        return {"action": "preview", "event": desired}
    now = datetime.now(timezone.utc) if now is None else now
    if now.tzinfo is None or _instant(desired, "start") <= now:
        raise ValueError("An active sync requires a future study time and aware clock")
    if not calendar_id:
        raise ValueError("An explicit calendar ID or primary is required")
    transport = transport or google_transport(os.environ.get("GOOGLE_CALENDAR_ACCESS_TOKEN"))
    path = f"/calendars/{quote(calendar_id, safe='')}/events"
    # timeMin compares event END, deliberately including in-progress sessions so
    # we don't accidentally schedule a second owned session alongside them.
    matching = transport("GET", path, params={
        "timeMin": now.astimezone(timezone.utc).replace(microsecond=0).isoformat(),
        "privateExtendedProperty": f"{MARKER}={NAMESPACE}",
        "showDeleted": "false",
        "maxResults": 2,
    })
    items = matching.get("items", [])
    if len(items) > 1 or matching.get("nextPageToken"):
        raise CalendarSafetyError("Multiple candidate sessions; refusing automatic cleanup or mutation")
    if items:
        return _reconcile(transport, path, items[0], desired, now)
    try:
        created = transport("POST", path, params={"sendUpdates": "none"}, body=desired)
    except CalendarHTTPError as exc:
        if exc.status != 409:
            raise
        existing = transport("GET", f"{path}/{quote(desired['id'], safe='')}")
        return _reconcile(transport, path, existing, desired, now)
    return {"action": "created", "event": created}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson", type=Path, required=True, help="Lesson JSON file")
    parser.add_argument("--mode", choices=MODE_LABELS, default="standard")
    parser.add_argument("--date", required=True)
    parser.add_argument("--start-time", required=True)
    parser.add_argument("--time-zone", default="Asia/Dhaka")
    parser.add_argument("--calendar-id", default="primary")
    parser.add_argument("--blocked", action="store_true", help="Skip Calendar access for a rest day or pause")
    parser.add_argument("--reminder-minutes", type=int, help="Opt into one popup this many minutes before the block")
    links = parser.add_mutually_exclusive_group(required=True)
    links.add_argument("--lesson-url")
    links.add_argument("--ref", help="Branch, tag, or commit for the generated GitHub lesson URL")
    parser.add_argument("--activate", action="store_true", help="Explicitly permit Google Calendar writes")
    args = parser.parse_args(argv)
    lesson = json.loads(args.lesson.read_text(encoding="utf-8"))
    link = args.lesson_url or lesson_url(lesson["topic_id"], args.ref)
    try:
        result = sync_event(lesson, mode=args.mode, date=args.date, start_time=args.start_time,
                            lesson_link=link, time_zone=args.time_zone, activate=args.activate,
                            calendar_id=args.calendar_id, blocked=args.blocked,
                            reminder_minutes=args.reminder_minutes)
    except (CalendarSafetyError, CalendarHTTPError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
