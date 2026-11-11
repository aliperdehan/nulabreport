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


if __name__ == "__main__":
    unittest.main()
