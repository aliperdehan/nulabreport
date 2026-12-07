"""Exercise nulabreport's kit with the pdfmd executable on PATH."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


PACKAGE = Path(__file__).resolve().parents[1] / "package"
REPORT = """---
title: Kit behaviour
author: Example Student
---

# Results

The sample result belongs in the report.
"""


@unittest.skipUnless(shutil.which("pdfmd") and shutil.which("kpsewhich"),
                     "needs pdfmd and kpsewhich")
class Kit(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name).resolve()
        (self.folder / "report.md").write_text(REPORT, encoding="utf-8")

    def pdfmd(self, *args):
        run = subprocess.run(
            ["pdfmd", *args], cwd=self.folder, capture_output=True, text=True, timeout=120,
        )
        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 0, output)
        return output

    def require_pdf_tools(self, *tools):
        for tool in ("lualatex", *tools):
            if not shutil.which(tool):
                self.skipTest(f"needs {tool} to check the kit PDF")
        lookup = subprocess.run(["kpsewhich", "irspec.sty"], cwd=self.folder,
                                capture_output=True, text=True, check=False)
        if lookup.returncode or not lookup.stdout.strip():
            self.skipTest("needs irspec.sty in TeX's search path")
        return Path(lookup.stdout.strip())

    def style_stamp(self, path):
        declaration = re.search(
            r"\\ProvidesPackage\s*\{[^}]+\}\s*\[(\d{4}/\d{2}/\d{2})\s+v?(\d+(?:\.\d+)+)",
            path.read_text(encoding="utf-8"),
        )
        self.assertIsNotNone(declaration, f"{path.name} has no dated version")
        return declaration.groups()

    def copy_kit(self):
        destination = self.folder / "kit"
        shutil.copytree(PACKAGE, destination)
        return destination / "nulabreport.kit"

    def build_pdf(self, kit, output):
        return self.pdfmd("--kit", str(kit), "--no-cache", "--no-attach-source",
                          "--no-backup", "--no-stamp", "-e", "lualatex",
                          "report.md", "-o", output)

    def test_declares_irspec_without_a_pin(self):
        listing = self.pdfmd("--kits", str(PACKAGE / "nulabreport.kit"))
        self.assertRegex(listing, r"(?m)^\s+dependencies\s+irspec$")
        self.assertNotRegex(listing, r"\bpins:?\s+irspec:")

    def test_dependency_selection_preserves_the_report(self):
        self.require_pdf_tools("pdftotext", "pdftoppm")
        baseline = self.copy_kit()
        text = baseline.read_text(encoding="utf-8")
        text, declarations = re.subn(r"(?m)^dependencies: \[irspec\]\n", "", text)
        self.assertEqual(declarations, 1)
        baseline.write_text(text, encoding="utf-8")

        self.build_pdf(baseline, "baseline.pdf")
        self.build_pdf(PACKAGE / "nulabreport.kit", "resolved.pdf")
        for command, extra in ((["pdftotext", "-layout"], ["-"]), (["pdftoppm", "-r", "100"], [])):
            original, resolved = [
                subprocess.check_output([*command, pdf, *extra], cwd=self.folder)
                for pdf in ("baseline.pdf", "resolved.pdf")
            ]
            self.assertTrue(original == resolved, f"{command[0]} output changed")

    def test_mode_pin_overrides_a_satisfied_root_pin(self):
        _, installed = self.style_stamp(self.require_pdf_tools())
        manifest = self.copy_kit()
        source = manifest.read_text(encoding="utf-8").replace(
            "dependencies: [irspec]\n", f"dependencies: [irspec]\nirspec: {installed}\n", 1,
        )
        manifest.write_text(source, encoding="utf-8")
        diagnostic = "kit-dependency-pin-missing"
        self.assertNotIn(diagnostic, self.build_pdf(manifest, "root-pin.pdf"))
        self.assertTrue((self.folder / "root-pin.pdf").is_file())

        absent = "999.999.999"
        manifest.write_text(source.replace("  genchem:\n", f"  genchem:\n    irspec: {absent}\n", 1),
                            encoding="utf-8")
        warning = self.build_pdf(manifest, "mode-pin.pdf")
        self.assertRegex(warning, rf"{diagnostic}: irspec has no copy matching '{re.escape(absent)}'")
        self.assertTrue((self.folder / "mode-pin.pdf").is_file())
