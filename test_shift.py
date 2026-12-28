import unittest
from datetime import timedelta
from shift import summarize, timestamp


class ShiftTest(unittest.TestCase):
    def calculate(self, *samples):
        start = timestamp("2026-01-01T08:00:00+07:00")
        rows = [{"at": (start + timedelta(seconds=t)).isoformat(), "state": s}
                for t, s in samples]
        return summarize(rows, start, start + timedelta(seconds=60), 30)

    def test_no_signal(self):
        self.assertEqual(self.calculate(), {"RUN": 0, "STOP": 0, "UNKNOWN": 60})

    def test_boundary_and_missing(self):
        times = self.calculate((-15, "RUN"), (30, "STOP"), (60, "RUN"))
        self.assertEqual(times, {"RUN": 15, "STOP": 30, "UNKNOWN": 15})

    def test_signal_quality(self):
        times = self.calculate((0, "RUN"), (5, "UNKNOWN"), (45, "RUN"))
        self.assertEqual(times, {"RUN": 20, "STOP": 0, "UNKNOWN": 40})

    def test_out_of_window(self):
        self.assertEqual(self.calculate((-60, "RUN"), (80, "STOP"))["UNKNOWN"], 60)

    def test_bad_order(self):
        for t in [0, 10]:
            with self.assertRaises(ValueError):
                self.calculate((10, "RUN"), (t, "STOP"))

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            self.calculate((10, "INVALID"))
        with self.assertRaises(ValueError):
            timestamp("2026-01-01T08:00:00")
