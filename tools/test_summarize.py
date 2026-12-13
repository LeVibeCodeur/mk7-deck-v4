"""Synthetic cases for the public report reader."""

import io
import unittest

from summarize import summarize


HEADER = """MK7 Deck 1.2.3 v4
# synthetic data
t_s;mode;fast;frames;fps;present;shown;skipped;failed;max_gap_ms;long_gaps;max_debt_ms;depth_tiles;depth_tile_ms
"""
ROW = "0.5;A;0;30;60;60;30;0;0;17;0;1;0;0\n"
SLOW = "1.5;A;0;30;30;28;28;1;1;39;2;21;60;4\n"


class ReportTest(unittest.TestCase):
    def test_weighting_and_units(self):
        data = summarize(io.StringIO(HEADER + ROW + SLOW))["groups"]["A normal"]
        self.assertEqual(data["seconds"], 1.5)
        self.assertEqual(data["guest_fps"], 40)
        self.assertEqual(data["present_fps"], 38.67)
        self.assertEqual(data["min_present_fps"], 28)
        self.assertEqual(data["ms_per_depth_tile"], 2)
        self.assertEqual((data["skipped"], data["failed"]), (1, 1))
        self.assertEqual((data["long_gaps"], data["max_gap_ms"]), (2, 39))

    def test_bounds_and_empty_ranges(self):
        text = HEADER + ROW + SLOW
        data = summarize(io.StringIO(text), after=0.5, until=1.5)["groups"]["A normal"]
        self.assertEqual((data["frames"], data["present_fps"]), (30, 28))
        with self.assertRaises(ValueError):
            summarize(io.StringIO(text), after=1.5)
        with self.assertRaises(ValueError):
            summarize(io.StringIO(text), after=1.5, until=0.5)

    def test_v3_separator_and_modes(self):
        text = "\ufeff" + HEADER.replace("v4", "v3") + ROW + "# switch\n"
        text += ROW.replace("0.5;A;0", "1.0;B;0") + ROW.replace("0.5;A;0", "1.5;A;1")
        result = summarize(io.StringIO(text))
        self.assertEqual(result["version"], "v3")
        self.assertEqual(set(result["groups"]), {"A normal", "B normal", "A fast"})
        self.assertIsNone(result["groups"]["B normal"]["ms_per_depth_tile"])

    def test_malformed_reports(self):
        for bad in ["", HEADER, HEADER + "0.1;A", HEADER + SLOW + ROW,
                    HEADER + ROW.replace("60", "nan"), HEADER + ROW.replace("60", "0")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                summarize(io.StringIO(bad))


if __name__ == "__main__":
    unittest.main()
