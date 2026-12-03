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


class HalfHeightTests(unittest.TestCase):
    def test_overlap_without_half_height_crossing_is_unresolved(self):
        t = np.linspace(0, 10, 10001)
        for amplitudes, unresolved in (((1000, 600), 1), ((600, 1000), 0)):
            with self.subTest(amplitudes=amplitudes):
                y = (amplitudes[0] * np.exp(-0.5 * ((t - 4) / 0.08) ** 2) +
                     amplitudes[1] * np.exp(-0.5 * ((t - 4.25) / 0.08) ** 2))
                peaks, _ = gc.find_peaks(
                    t, y, wanted=[(4, "first", False), (4.25, "second", False)],
                    baseline="none")
                p = peaks[unresolved]
                self.assertTrue(np.isnan(p["w_half"]), p)
                self.assertTrue(np.isnan(p["tri_area"]))
                self.assertIsNone(p["tri_pct"])
                self.assertTrue(all(np.isfinite(p["area"]) for p in peaks))
                self.assertAlmostEqual(sum(p["pct"] for p in peaks), 100)
                other = peaks[1 - unresolved]
                self.assertGreater(other["w_half"], 0)
                self.assertLessEqual(other["w_half"], other["end"] - other["start"])

    def test_isolated_gaussian_width_and_exact_half_height_samples(self):
        t = np.linspace(0, 10, 10001)
        width = 0.08
        y = 1000 * np.exp(-0.5 * ((t - 4) / width) ** 2)
        peaks, _ = gc.find_peaks(t, y, wanted=[(4, "single", False)], baseline="none")
        self.assertAlmostEqual(peaks[0]["w_half"], 2 * np.sqrt(2 * np.log(2)) * width,
                               delta=t[1] - t[0])
        self.assertEqual(peaks[0]["tri_pct"], 100)
        ys = np.array([0., 5., 10., 5., 0.])
        p = gc.measure_peak(np.arange(5.), ys, ys, np.zeros(5), 2, 1)
        self.assertEqual(p["w_half"], 2)


class BatchNameTests(unittest.TestCase):
    def test_colliding_stems_get_only_the_distinguishing_path(self):
        import contextlib, io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            got = gc.batch_stems(["/x/A/run.RAW", "/x/B/run.RAW", "/x/other.RAW"])
        self.assertEqual(got, ["A-run", "B-run", "other"])
        self.assertIn("A-run", err.getvalue())
        self.assertIn("B-run", err.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            rev = gc.batch_stems(["/x/B/run.RAW", "/x/A/run.RAW"])
        self.assertEqual(rev, ["B-run", "A-run"])
        with contextlib.redirect_stderr(io.StringIO()):
            deep = gc.batch_stems(["/x/A/s/run.RAW", "/x/B/s/run.RAW"])
        self.assertEqual(deep, ["A-run", "B-run"])

    def test_repeated_file_stems_follow_the_loaded_implementation(self):
        sources = ["/x/A/run.RAW", "/x/A/../A/run.RAW"]
        if gc.__name__ == "irspec.gc_tool":
            self.assertEqual(gc.batch_stems(sources), ["run", "run"])
        else:
            # The preserved implementation predates irspec 0.3.4's full-run/crop policy.
            with self.assertRaises(SystemExit):
                gc.batch_stems(sources)

    @unittest.skipUnless(gc.__name__ == "irspec.gc_tool",
                         "superseded gc_tool refuses repeated RAW files (before irspec 0.3.4)")
    def test_repeated_file_entries_share_csvs(self):
        import contextlib, io, tempfile
        from unittest.mock import patch

        def fake_raw(src):
            t = np.linspace(0, 1, 101)
            return {"time": t, "signal": 100 + 500 * np.exp(-0.5 * ((t - 0.5) / 0.03) ** 2),
                    "meta": {"detector": "FID"}}

        for crop in (None, {"xmin": 0.2, "xmax": 0.8}):
            with self.subTest(crop=crop), tempfile.TemporaryDirectory() as d, \
                    contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()), \
                    patch.object(gc, "read_raw", side_effect=fake_raw), \
                    patch.object(gc, "write_xcalibur_csv", wraps=gc.write_xcalibur_csv) as archival, \
                    patch.object(gc, "write_plain_csv", wraps=gc.write_plain_csv) as plain:
                work = Path(d)
                manifest = [{"raw": "/x/A/run.RAW"}, {"raw": "/x/A/../A/run.RAW"}]
                if crop is not None:
                    manifest[1]["crop"] = crop
                gc.batch(manifest, d, str(work / "o.md"))
                archival.assert_called_once()
                plain.assert_called_once()
                self.assertEqual({p.name for p in (work / "csv").iterdir()}, {"run.csv"})
                expected = {"run_plain.csv", "run_crop.csv"} if crop else {"run_plain.csv"}
                self.assertEqual({p.name for p in (work / "plain").iterdir()}, expected)
                md = (work / "o.md").read_text()
                self.assertEqual(md.count(r"\chromatogram"), 2)
                self.assertEqual(md.count("{plain/run_plain.csv}"), 1 if crop else 2)
                self.assertEqual(md.count("{plain/run_crop.csv}"), 1 if crop else 0)

    @unittest.skipUnless(gc.__name__ == "irspec.gc_tool",
                         "superseded gc_tool refuses repeated RAW files (before irspec 0.3.4)")
    def test_two_crops_of_the_same_file_are_refused(self):
        import tempfile
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as d, patch.object(gc, "read_raw") as reader:
            manifest = [{"raw": "/x/A/run.RAW", "crop": {"xmin": 0.1, "xmax": 0.9}},
                        {"raw": "/x/A/../A/run.RAW", "crop": {"xmin": 0.2, "xmax": 0.8}}]
            with self.assertRaisesRegex(SystemExit, "has two crop entries"):
                gc.batch(manifest, d, str(Path(d) / "o.md"))
            reader.assert_not_called()
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_batch_writes_distinct_files_for_colliding_names(self):
        import contextlib, io, tempfile, os
        def fake_raw(src):
            n = 50
            sig = np.full(n, 100.0 if "/A/" in src else 900.0)
            return {"time": np.linspace(0, 1, n), "signal": sig,
                    "meta": {"detector": "FID"}}
        real = gc.read_raw
        gc.read_raw = fake_raw
        try:
            with tempfile.TemporaryDirectory() as d, \
                    contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                md = os.path.join(d, "o.md")
                gc.batch([{"raw": "/x/A/run.RAW"}, {"raw": "/x/B/run.RAW"}], d, md)
                a = open(os.path.join(d, "plain", "A-run_plain.csv")).read()
                b = open(os.path.join(d, "plain", "B-run_plain.csv")).read()
                self.assertNotEqual(a, b)
                self.assertFalse(os.path.exists(os.path.join(d, "plain", "run_plain.csv")))
        finally:
            gc.read_raw = real


if __name__ == "__main__":
    unittest.main()
