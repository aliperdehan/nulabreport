"""Exercise nulabreport's kit with the pdfmd executable on PATH."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


PACKAGE = Path(__file__).resolve().parents[1] / "package"
STYLE_STAMP = re.compile(
    r"(\\ProvidesPackage\s*\{[^}]+\}\s*\[)(\d{4}/\d{2}/\d{2})\s+v?(\d+(?:\.\d+)+)"
)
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
        return self.installed_irspec()

    def installed_irspec(self):
        lookup = subprocess.run(["kpsewhich", "irspec.sty"], cwd=self.folder,
                                capture_output=True, text=True, check=False)
        if lookup.returncode or not lookup.stdout.strip():
            self.skipTest("needs irspec.sty in TeX's search path")
        return Path(lookup.stdout.strip())

    def style_stamp(self, path):
        declaration = STYLE_STAMP.search(path.read_text(encoding="utf-8"))
        self.assertIsNotNone(declaration, f"{path.name} has no dated version")
        return declaration.group(2, 3)

    def check_shadow(self, shared, *, style=False):
        local = self.folder / shared.name
        content = shared.read_text(encoding="utf-8")
        if style:
            date, version = self.style_stamp(shared)
            # A dependency only shadows the installed style when pdfmd selects it.
            content = STYLE_STAMP.sub(r"\g<1>2099/12/31 v99.0.0", content, count=1)
        local.write_text(content, encoding="utf-8")

        args = ("--doctor", "report.md", "--kit", str(PACKAGE / "nulabreport.kit"),
                "--path-style", "full")
        diagnostic = "kit-resource-hidden"
        notes = [line for line in self.pdfmd(*args).splitlines()
                 if line.startswith(f"NOTE  {diagnostic}:") and str(local) in line]
        self.assertEqual(len(notes), 1, notes)
        self.assertIn(str(shared), notes[0])
        if style:
            self.assertIn(f"{local} (2099/12/31 v99.0.0)", notes[0])
            self.assertIn(f"{shared} ({date} v{version})", notes[0])
        self.assertNotIn(diagnostic, self.pdfmd(*args, "--mute", diagnostic))

    def copy_kit(self):
        destination = self.folder / "kit"
        shutil.copytree(PACKAGE, destination, ignore_dangling_symlinks=True)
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
        self.assertIn(f"{diagnostic}: irspec.sty has no copy matching '{absent}'", warning)
        self.assertTrue((self.folder / "mode-pin.pdf").is_file())

    def test_local_style_and_filter_shadow_notes_can_be_muted(self):
        for shared in (PACKAGE / "nulabreport.sty", PACKAGE / "metadata" / "nulabreport.lua"):
            with self.subTest(name=shared.name):
                self.check_shadow(shared, style=shared.suffix == ".sty")

    def test_selected_local_irspec_shadow_note_can_be_muted(self):
        self.check_shadow(self.installed_irspec(), style=True)

    def test_calc_display_in_every_mode_and_report_override(self):
        source = PACKAGE.parent / "tests" / "kit-calculation.md"
        report = self.folder / "report.md"
        shutil.copyfile(source, report)
        output = self.folder / "report.tex"
        plain = "Total mass: m = 5 * 2 = 10.00~g"
        display = r"\[\text{Total mass: } m = 5\cdot 2 = 10.00 \text{ g}\]"

        def convert(*args):
            self.pdfmd(*args, "--no-cache", "--no-backup",
                       "--stop-at", "tex", "report.md", "-o", output.name)
            return output.read_text(encoding="utf-8")

        self.assertIn(plain.replace("~", " "), convert())
        for mode in ("genchem", "qca", "orgchem", "biochem", "phys", "prelab", "pres"):
            with self.subTest(mode=mode):
                self.assertIn(display, convert("--kit", f"nulabreport:{mode}"))

        report.write_text(
            source.read_text(encoding="utf-8").replace(
                "studentid: TEST-ID\n", "studentid: TEST-ID\npdfmd-options: {calc: {typeset: false}}\n", 1,
            ),
            encoding="utf-8",
        )
        self.assertIn(plain, convert("--kit", "nulabreport:genchem"))
