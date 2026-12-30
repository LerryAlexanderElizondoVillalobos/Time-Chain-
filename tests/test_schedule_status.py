import datetime as dt
import unittest

from monitoring.schedule_status import next_nominal_slot


class ScheduleStatusTests(unittest.TestCase):
    def test_next_slot_before_offset_boundary(self):
        epoch = int(dt.datetime(2026, 1, 1, 0, 1, 59, tzinfo=dt.timezone.utc).timestamp())
        self.assertEqual(
            next_nominal_slot(epoch),
            dt.datetime(2026, 1, 1, 0, 2, tzinfo=dt.timezone.utc),
        )

    def test_next_slot_at_boundary_advances_five_minutes(self):
        epoch = int(dt.datetime(2026, 1, 1, 0, 2, tzinfo=dt.timezone.utc).timestamp())
        self.assertEqual(
            next_nominal_slot(epoch),
            dt.datetime(2026, 1, 1, 0, 7, tzinfo=dt.timezone.utc),
        )


if __name__ == "__main__":
    unittest.main()
