"""Synthetic regressions for spectrum calibration and plot output."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import spectrum_digitize as sd


class CalibrationTests(unittest.TestCase):
    def test_missing_major_ticks_keep_detected_period(self):
        # Ten minor grid positions per labelled step; two majors are lost.
        ticks = [(100 + 8 * k, 15 if k % 10 == 0 else 5)
                 for k in range(51) if k not in (20, 40)]
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                a, b, majors, residual = sd.calibrate(
                    ticks, "200:-20", "test ruler", [], reverse=reverse)
                indices = np.array([0, 10, 30, 50])
                expected = 200 - 2 * (50 - indices if reverse else indices)
                np.testing.assert_allclose([v for _, v in majors], expected)
                np.testing.assert_allclose(a * np.array([100, 500]) + b,
                                           [100, 200] if reverse else [200, 100])
                self.assertAlmostEqual(residual, 0)

    def test_one_length_ticks_use_each_grid_position(self):
        ticks = [(100 + 8 * k, 5) for k in range(11) if k != 5]
        _, _, majors, _ = sd.calibrate(ticks, "0:1", "test ruler", [])
        np.testing.assert_allclose([v for _, v in majors],
                                   [k for k in range(11) if k != 5])


if __name__ == "__main__":
    unittest.main()
