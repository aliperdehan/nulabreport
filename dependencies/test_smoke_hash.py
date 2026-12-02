"""Regression tests for smoke-test input fingerprints."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("smoke_hash", Path(__file__).with_name("smoke-hash.py"))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class PdfmdFingerprintTests(unittest.TestCase):
    def test_selected_installed_launcher_and_implementation_are_fingerprinted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            module = root / "pdfmd.py"
            module.write_text("def main():\n    print('pdfmd 1')\n", encoding="utf-8")
            launcher = root / "pdfmd"
            launcher.write_text(f"#!{sys.executable}\nimport pdfmd\npdfmd.main()\n", encoding="utf-8")
            launcher.chmod(0o755)
            with patch.dict(os.environ, {**os.environ, "PATH": str(root) + os.pathsep + os.environ.get("PATH", "")}), \
                    patch.object(h.os.path, "expanduser", side_effect=lambda _: str(root / "absent")):
                first = h.snapshot(root)["files"]
                module.write_text("def main():\n    print('pdfmd 2')\n", encoding="utf-8")
                second = h.snapshot(root)["files"]
            self.assertNotEqual(first.get("<pdfmd source>/" + str(module.resolve())),
                                second.get("<pdfmd source>/" + str(module.resolve())))


class PartsFingerprintTests(unittest.TestCase):
    def test_linked_tex_input_invalidates_parts_only(self):
        root = Path(__file__).resolve().parents[1]
        files = {"examples/tex/tex/scheme-demo.tex": "before"}
        before = h.section_hashes(files, str(root))
        files["examples/tex/tex/scheme-demo.tex"] = "after"
        after = h.section_hashes(files, str(root))
        self.assertNotEqual(before["parts"], after["parts"])
        self.assertEqual(before["templates"], after["templates"])
        self.assertEqual(before["plotcache"], after["plotcache"])


class PassStampTests(unittest.TestCase):
    def test_pass_stamp_stays_outside_the_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            checkout = temp / "checkout"
            (checkout / "dependencies").mkdir(parents=True)
            snapshot = temp / "snapshot.json"
            snapshot.write_text('{"hash":"test","date":"2026-12-02"}', encoding="utf-8")
            env = {**os.environ, "TMPDIR": str(temp), "SMOKE_HASH_ROOT": str(checkout)}
            command = [sys.executable, h.__file__]
            subprocess.run([*command, "record", str(snapshot), "full"], env=env, check=True)
            self.assertEqual(list((checkout / "dependencies").iterdir()), [])
            subprocess.run([*command, "check", str(snapshot), "full"], env=env,
                           capture_output=True, check=True)


if __name__ == "__main__":
    unittest.main()
