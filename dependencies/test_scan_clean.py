"""Synthetic regressions for tools/scan_clean.py."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import scan_clean as sc


def run(path_in, out_jpg, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        sc.process(str(path_in), None, str(out_jpg), **kw)
    return out.getvalue(), err.getvalue()


def page(w, h):
    a = np.full((h, w, 3), 245, np.uint8)
    a[h // 4:h // 4 + 6, w // 8:w - w // 8] = 20   # a rule of "ink"
    return a


class OrientationTests(unittest.TestCase):
    def test_exif_orientation_is_applied_to_the_pixels(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d, "p.jpg"), Path(d, "o.jpg")
            im = Image.fromarray(page(1200, 800))
            exif = Image.Exif()
            exif[0x0112] = 6            # displayed rotated 90 degrees clockwise
            im.save(src, "JPEG", exif=exif)
            run(src, out, min_paper_frac=0)
            with Image.open(out) as o:
                self.assertGreater(o.size[1], o.size[0])   # portrait, as displayed


if __name__ == "__main__":
    unittest.main()
