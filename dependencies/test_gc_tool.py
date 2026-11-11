"""Synthetic quantitative regressions for GC peak measurements."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gc_tool as gc


class MissingSamplesTests(unittest.TestCase):
    def test_peak_cut_by_exclusion_is_not_measured(self):
        t = np.linspace(0, 10, 1001)
        for centre, lo, hi in ((4, 4.10, 7), (6, 3, 5.90)):
            with self.subTest(centre=centre):
                y = 1000 * np.exp(-0.5 * ((t - centre) / 0.7) ** 2)
                y[(t >= lo) & (t <= hi)] = np.nan
                with self.assertRaisesRegex(SystemExit, "missing samples"):
                    gc.find_peaks(t, y, wanted=[(centre, "cut peak", False)], baseline="none")
                peaks, _ = gc.find_peaks(t, y, baseline="none")
                self.assertEqual(peaks, [], "a truncated peak must not acquire a fabricated area")

    def test_complete_peaks_on_both_sides_match_separate_runs(self):
        t = np.linspace(0, 10, 1001)
        y = (1000 * np.exp(-0.5 * ((t - 2) / 0.12) ** 2) +
             600 * np.exp(-0.5 * ((t - 8) / 0.15) ** 2) +
             np.resize([-1., 0., 1., 0.], len(t)))
        gap = (t >= 4) & (t <= 6)
        y[gap] = np.nan
        wanted = [(2, "left", False), (8, "right", False)]
        for baseline in ("none", "auto", "flat", "0,4,6,10"):
            with self.subTest(baseline=baseline):
                peaks, sigma = gc.find_peaks(t, y, wanted=wanted, baseline=baseline)
                self.assertTrue(np.isfinite(sigma))
                self.assertEqual(len(peaks), 2)
                for p, spec, mask in zip(peaks, wanted, (t < 4, t > 6)):
                    separate, _ = gc.find_peaks(t[mask], y[mask], wanted=[spec], baseline=baseline)
                    for key in ("tR", "h", "w_half", "area", "tri_area", "start", "end"):
                        self.assertAlmostEqual(p[key], separate[0][key], msg=key)
                    window = (t >= p["start"]) & (t <= p["end"])
                    self.assertTrue(np.isfinite(y[window]).all())
                    self.assertEqual(p["i"], int(np.argmin(abs(t - p["tR"]))))
                self.assertAlmostEqual(sum(p["pct"] for p in peaks), 100)

    def test_empty_and_isolated_finite_segments_have_no_peaks(self):
        t = np.arange(7, dtype=float)
        for y in (np.full(7, np.nan), np.array([np.nan, 1, np.nan, 2, 3, np.nan, 4])):
            with self.subTest(y=y):
                peaks, sigma = gc.find_peaks(t, y)
                self.assertEqual(peaks, [])
                self.assertTrue(np.isfinite(sigma))


if __name__ == "__main__":
    unittest.main()
