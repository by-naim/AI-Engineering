"""No credential or live Google dependency is required to exercise Calendar sync."""
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from automation.calendar_sync import (
    CalendarHTTPError, CalendarSafetyError, event_id, main, preview_event, sync_event,
)

LESSON = {"title": "Test and deploy a model", "topic_id": "career-002",
          "estimated_minutes": {"quick": 35, "standard": 75, "deep": 120}}
OPTIONS = {"mode": "quick", "date": "2030-01-02", "start_time": "19:00",
           "lesson_link": "https://example.com/lesson"}
NOW = datetime(2030, 1, 1, 13, tzinfo=timezone.utc)


def owned(**overrides):
    return {
        **preview_event(LESSON, **OPTIONS), "creator": {"self": True}, "organizer": {"self": True},
        "status": "confirmed", "etag": '"etag-1"', **overrides,
    }


class CalendarSyncTests(unittest.TestCase):
    def test_preview_has_no_network_and_uses_lesson_duration_and_zone(self):
        transport = Mock(side_effect=AssertionError("Preview cannot access transport"))
        event = sync_event(LESSON, transport=transport, **OPTIONS)["event"]
        self.assertEqual(event["id"], event_id("2030-01-02"))
        self.assertEqual(event["start"]["dateTime"], "2030-01-02T19:00:00+06:00")
        self.assertEqual(event["end"]["dateTime"], "2030-01-02T19:35:00+06:00")
        self.assertEqual(event["visibility"], "private")
        self.assertIn(OPTIONS["lesson_link"], event["description"])
        self.assertNotIn("attendees", event)
        self.assertEqual(event["reminders"], {"useDefault": False, "overrides": []})
        self.assertIn("skip this optional block", event["description"])
        transport.assert_not_called()

    def test_cli_preview_does_not_need_credentials(self):
        directory = Path(__file__).resolve().parents[1]
        with patch("sys.stdout", new_callable=io.StringIO) as output, patch(
            "automation.calendar_sync.google_transport", side_effect=AssertionError("No network"),
        ):
            main(["--lesson", str(directory / "curriculum/lessons/foundations-001.json"),
                  "--mode", "deep", "--date", "2030-01-02", "--start-time", "19:00",
                  "--ref", "feat/foundation-resource-library"])
        self.assertEqual(json.loads(output.getvalue())["action"], "preview")

    def test_creates_without_attendees_idempotently(self):
        event = owned()
        transport = Mock(side_effect=[{"items": []}, event, {"items": [event]}])
        self.assertEqual(sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
                         ["action"], "created")
        self.assertEqual(sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
                         ["action"], "unchanged")
        self.assertEqual([call.args[0] for call in transport.call_args_list], ["GET", "POST", "GET"])
        self.assertEqual(transport.call_args_list[1].kwargs["params"], {"sendUpdates": "none"})

    def test_updates_only_owned_fields_with_ETag_and_preserves_id_and_marker(self):
        current = owned()
        transport = Mock(side_effect=[{"items": [current]}, current])
        result = sync_event(
            LESSON, activate=True, transport=transport, now=NOW, **{**OPTIONS, "date": "2030-01-03"}
        )
        self.assertEqual(result["action"], "updated")
        patch_call = transport.call_args_list[1]
        self.assertEqual(patch_call.args[0], "PATCH")
        self.assertTrue(patch_call.args[1].endswith(current["id"]))
        self.assertEqual(patch_call.kwargs["headers"], {"If-Match": '"etag-1"'})
        self.assertEqual(set(patch_call.kwargs["body"]), {"summary", "description", "start", "end", "visibility", "reminders"})
        self.assertEqual(patch_call.kwargs["body"]["start"]["dateTime"], "2030-01-03T19:00:00+06:00")

    def test_refuses_wrong_id_owner_guests_no_etag_and_pagination(self):
        missing_marker = deepcopy(owned())
        missing_marker.pop("extendedProperties")
        for result in (
            {"items": [owned(id="somethingelse")]},
            {"items": [owned(organizer={"self": False})]},
            {"items": [owned(attendees=[{"email": "other@example.com"}])]},
            {"items": [missing_marker]},
            {"items": [owned(etag="", summary="changed")]},
            {"items": [owned(), owned()]},
            {"items": [], "nextPageToken": "more"},
        ):
            with self.subTest(result=result):
                transport = Mock(return_value=result)
                with self.assertRaises(CalendarSafetyError):
                    sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
                transport.assert_called_once()

    def test_conflicting_insert_checks_ownership_instead_of_overwriting(self):
        for existing, fail in ((owned(), False), (owned(creator={"self": False}), True)):
            transport = Mock(side_effect=[{}, CalendarHTTPError(409), existing])
            if fail:
                with self.assertRaises(CalendarSafetyError):
                    sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
            else:
                self.assertEqual(sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
                                 ["action"], "unchanged")
            self.assertEqual([x.args[0] for x in transport.call_args_list], ["GET", "POST", "GET"])

    def test_refuses_past_destination_and_in_progress_session(self):
        transport = Mock()
        with self.assertRaises(ValueError):
            sync_event(LESSON, activate=True, transport=transport, now=NOW,
                       **{**OPTIONS, "date": "2000-01-01"})
        transport.assert_not_called()
        transport.return_value = {"items": [owned()]}
        with self.assertRaises(CalendarSafetyError):
            sync_event(LESSON, activate=True, transport=transport,
                       now=datetime(2030, 1, 2, 13, 15, tzinfo=timezone.utc),
                       **{**OPTIONS, "date": "2030-01-03"})
        transport.assert_called_once()

    def test_ambiguous_custom_time_is_rejected(self):
        with self.assertRaises(ValueError):
            preview_event(LESSON, **{**OPTIONS, "date": "2030-11-03", "start_time": "01:30"},
                          time_zone="America/New_York")

    def test_activated_rest_or_pause_has_no_calendar_access_or_credential_lookup(self):
        transport = Mock(side_effect=AssertionError("Calendar accessed when blocked"))
        with patch("automation.calendar_sync.google_transport", side_effect=AssertionError("Authentication needed")):
            result = sync_event(LESSON, activate=True, blocked=True, transport=transport,
                                **{**OPTIONS, "date": "invalid"})
        self.assertEqual(result, {"action": "blocked", "event": None})
        transport.assert_not_called()

    def test_updates_existing_managed_popup_to_silent_by_default(self):
        current = owned(reminders={"useDefault": False, "overrides": [{"method": "popup", "minutes": 10}]})
        transport = Mock(side_effect=[{"items": [current]}, owned()])
        result = sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
        self.assertEqual(result["action"], "updated")
        self.assertEqual(transport.call_args_list[1].kwargs["body"]["reminders"],
                         {"useDefault": False, "overrides": []})

    def test_opt_in_popup_requires_explicit_valid_minutes(self):
        transport = Mock(side_effect=[{"items": []}, owned()])
        sync_event(LESSON, activate=True, transport=transport, now=NOW, reminder_minutes=12, **OPTIONS)
        self.assertEqual(transport.call_args_list[1].kwargs["body"]["reminders"],
                         {"useDefault": False, "overrides": [{"method": "popup", "minutes": 12}]})
        with self.assertRaises(ValueError):
            preview_event(LESSON, reminder_minutes=-1, **OPTIONS)

    def test_calendar_default_notifications_are_explicitly_disabled(self):
        current = owned(reminders={"useDefault": True})
        transport = Mock(side_effect=[{"items": [current]}, owned()])
        sync_event(LESSON, activate=True, transport=transport, now=NOW, **OPTIONS)
        self.assertFalse(transport.call_args_list[1].kwargs["body"]["reminders"]["useDefault"])

    def test_repeated_future_moves_reuse_one_event_and_never_backfill(self):
        events = {}
        methods = []

        def fake(method, path, *, params=None, body=None, headers=None):
            methods.append(method)
            if method == "GET":
                self.assertIn("timeMin", params)
                return {"items": list(events.values())}
            if method == "POST":
                new = owned(**body)
                events[new["id"]] = new
                return new
            if method == "PATCH":
                current = events[path.rsplit("/", 1)[-1]]
                current.update(body)
                return current
            self.fail(f"Unexpected Calendar call {method}")

        for date in ("2030-01-02", "2030-01-03", "2030-01-05", "2030-01-05"):
            sync_event(LESSON, activate=True, transport=fake, now=NOW, **{**OPTIONS, "date": date})
        self.assertEqual(len(events), 1)
        self.assertEqual(methods, ["GET", "POST", "GET", "PATCH", "GET", "PATCH", "GET"])
