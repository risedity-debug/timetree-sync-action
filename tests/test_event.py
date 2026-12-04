import sys
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from models.event import Event

TOKYO = ZoneInfo("Asia/Tokyo")
CALENDAR_CODE = "test-calendar"


def timetree_event(start: datetime, end: datetime, all_day: bool) -> Event:
    return Event.from_timetree(
        {
            "id": "event-1",
            "title": "テスト予定",
            "start_at": int(start.timestamp() * 1000),
            "end_at": int(end.timestamp() * 1000),
            "start_timezone": "Asia/Tokyo",
            "end_timezone": "Asia/Tokyo",
            "all_day": all_day,
            "location": "",
            "note": "",
        }
    )


class TestAllDayEventToGoogle(unittest.TestCase):
    def test_single_day_all_day_event_ends_the_next_day(self):
        # TimeTree represents a single all-day event with start == end
        # (the end date is inclusive).
        day = datetime(2026, 12, 5, tzinfo=TOKYO)
        google = timetree_event(day, day, all_day=True).to_google(CALENDAR_CODE)

        self.assertEqual(google["start"], {"date": "2026-12-05"})
        # Google Calendar's end date is exclusive, so it must be +1 day.
        self.assertEqual(google["end"], {"date": "2026-12-06"})

    def test_multi_day_all_day_event_ends_the_day_after_the_last_day(self):
        start = datetime(2026, 12, 5, tzinfo=TOKYO)
        last_day = datetime(2026, 12, 7, tzinfo=TOKYO)
        google = timetree_event(start, last_day, all_day=True).to_google(
            CALENDAR_CODE
        )

        self.assertEqual(google["start"], {"date": "2026-12-05"})
        self.assertEqual(google["end"], {"date": "2026-12-08"})

    def test_timed_event_is_unchanged(self):
        start = datetime(2026, 12, 5, 10, 0, tzinfo=TOKYO)
        end = datetime(2026, 12, 5, 11, 0, tzinfo=TOKYO)
        google = timetree_event(start, end, all_day=False).to_google(CALENDAR_CODE)

        self.assertEqual(google["start"]["dateTime"], start.isoformat())
        self.assertEqual(google["end"]["dateTime"], end.isoformat())


if __name__ == "__main__":
    unittest.main()
