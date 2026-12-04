"""Library merge regressions: indentation and duplicate-key protection."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import update as u


class LibraryMergeTests(unittest.TestCase):
    mine = "% My value\n  \\DeclareChemical{water}{mm=999}\n"
    release = "\\DeclareChemical{water}{mm=18}\n\\DeclareChemical{ethanol}{mm=46}\n"

    def test_indented_entry_is_kept_once_with_comments(self):
        for indent in ("  ", "\t", " \t "):
            with self.subTest(indent=repr(indent)):
                mine = self.mine.replace("  ", indent)
                plan = u.plan_merge(mine, self.release, "chem")
                self.assertEqual([e.key for e in plan["missing"]], ["ethanol"])
                merged = u.apply_merge(mine, plan, set(), "test")
                entries = u.parse(merged, "chem")
                self.assertEqual([e.key for e in entries], ["water", "ethanol"])
                self.assertTrue(merged.startswith(mine.rstrip()))
                self.assertIn("mm=999", entries[0].text)
                self.assertEqual(u.plan_merge(merged, self.release, "chem")["missing"], [])

    def test_take_and_untouched_correction_replace_indented_entry(self):
        plan = u.plan_merge(self.mine, self.release, "chem")
        taken = u.apply_merge(self.mine, plan, {"water"}, "test")
        self.assertEqual([e.key for e in u.parse(taken, "chem")], ["water", "ethanol"])
        self.assertNotIn("mm=999", taken)
        mine = self.mine.replace("999", "18")
        corrected = self.release.replace("18", "18.015")
        plan = u.plan_merge(mine, corrected, "chem", u.entry_hashes(self.release, "chem"))
        self.assertEqual([m.key for m, _ in plan["update"]], ["water"])
        self.assertIn("mm=18.015", u.apply_merge(mine, plan, set(), "test"))

    def test_parser_rejects_duplicate_chemical_and_bibliography_keys(self):
        for kind, text in (("chem", self.mine + "\\DeclareChemical{water}{mm=18}\n"),
                           ("chem", self.mine + self.mine),
                           ("bib", "@misc{water,title={A}}\n@book{water,title={B}}\n"),
                           ("bib", "@misc{water,title={A}}\n" * 2)):
            with self.subTest(kind=kind):
                with self.assertRaisesRegex(ValueError, "duplicate.*water"):
                    u.parse(text, kind)

    def test_sync_backs_up_and_preserves_indented_entry(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp)
            mine, release = root / "chemicals.tex", root / "release.tex"
            mine.write_text(self.mine)
            release.write_text(self.release)
            self.assertTrue(u.sync_lib(mine, release, True, set(), "test"))
            self.assertEqual([e.key for e in u.parse(mine.read_text(), "chem")], ["water", "ethanol"])
            self.assertIn(self.mine, mine.read_text())
            copies = list((root / u.BACKUP_DIR).iterdir())
            self.assertEqual(len(copies), 1)
            self.assertEqual(copies[0].read_text(), self.mine)
            self.assertTrue(u.sync_lib(mine, release, True, set(), "test"))
            self.assertEqual(len(list((root / u.BACKUP_DIR).iterdir())), 1)

    def test_duplicate_inputs_are_refused_before_writing(self):
        for side in ("mine", "release"):
            with self.subTest(side=side), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                mine, release = root / "chemicals.tex", root / "release.tex"
                mine.write_text(self.mine if side == "mine" else "")
                release.write_text(self.release)
                target = mine if side == "mine" else release
                target.write_text(target.read_text() + "\\DeclareChemical{water}{mm=20}\n")
                before = mine.read_bytes()
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    result = u.sync_lib(mine, release, True, set(), "test")
                self.assertFalse(result)
                self.assertIn("duplicate", output.getvalue())
                self.assertEqual(mine.read_bytes(), before)
                self.assertFalse((root / u.BACKUP_DIR).exists())
                self.assertFalse(mine.with_suffix(".tex.tmp").exists())

    def test_duplicate_merge_output_is_refused_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mine, release = root / "chemicals.tex", root / "release.tex"
            mine.write_text("\\DeclareChemical{water}{mm=999}\n")
            release.write_text(self.release)
            duplicate = mine.read_text() + self.release
            with patch.object(u, "apply_merge", return_value=duplicate), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                result = u.sync_lib(mine, release, True, set(), "test")
            self.assertFalse(result)
            self.assertIn("duplicate", output.getvalue())
            self.assertEqual(mine.read_text(), "\\DeclareChemical{water}{mm=999}\n")
            self.assertFalse((root / u.BACKUP_DIR).exists())

    def test_cli_refuses_duplicates_without_traceback_or_sync_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mine = root / "chemicals.tex"
            before = "\\DeclareChemical{water}{mm=999}\n\\DeclareChemical{water}{mm=1}\n"
            mine.write_text(before)
            result = subprocess.run(
                [sys.executable, u.__file__, "sync", str(root), "--apply", "--brief"],
                env={**os.environ}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("duplicate", result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(mine.read_text(), before)
            self.assertFalse((root / u.SYNC_RECORD).exists())
            self.assertFalse((root / u.BACKUP_DIR).exists())


class EncodingTests(unittest.TestCase):
    def test_sync_reads_and_writes_utf8_under_legacy_default(self):
        original_open = Path.open

        def legacy_open(path, mode="r", *args, **kwargs):
            if "b" not in mode and kwargs.get("encoding") in (None, "locale"):
                kwargs["encoding"] = "cp1252"
            return original_open(path, mode, *args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mine, release = root / "nulab.bib", root / "release.bib"
            mine.write_bytes("@misc{mine,title={Existing}}\n".encode("utf-8"))
            release.write_bytes("@misc{new,title={Ł}}\n".encode("utf-8"))
            with patch.object(Path, "open", legacy_open), contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(u.sync_lib(mine, release, True, set(), "test"))
            self.assertIn("Ł", mine.read_bytes().decode("utf-8"))

    def test_git_decodes_utf8(self):
        with patch.object(u.subprocess, "run") as run:
            u.git("show", "HEAD:package/library/nulab.bib")
        self.assertEqual(run.call_args.kwargs.get("encoding"), "utf-8")


if __name__ == "__main__":
    unittest.main()
