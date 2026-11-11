"""Synthetic regressions for tools/tlc_contour.py (output size and width)."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import tlc_contour as tlc


def noise(h, w, seed=0):
    rng = np.random.default_rng(seed)
    return np.where(rng.random((h, w)) < 0.5, 0, 255).astype(np.uint8)


def png_width(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size[0]


class SaveTests(unittest.TestCase):
    def test_small_image_is_saved_at_its_own_width(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "o.png")
            width, kb = tlc.save_under_budget(np.full((300, 500), 255, np.uint8), out)
            self.assertEqual(width, 500)
            self.assertEqual(png_width(out), 500)

    def test_unattainable_budget_writes_the_smallest_candidate_and_warns(self):
        arr = noise(900, 700)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "o.png")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                width, kb = tlc.save_under_budget(arr, out, target_kb=1)
            self.assertEqual(width, min(tlc.WIDTHS))
            self.assertEqual(png_width(out), min(tlc.WIDTHS))
            self.assertAlmostEqual(os.path.getsize(out) / 1024, kb, delta=0.01)
            self.assertIn("budget", err.getvalue())
            self.assertIn(f"{kb:.1f} KB", err.getvalue())

    def test_a_met_budget_gives_no_warning(self):
        with tempfile.TemporaryDirectory() as d:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                tlc.save_under_budget(np.full((300, 2000), 255, np.uint8),
                                      os.path.join(d, "o.png"))
            self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
