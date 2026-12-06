"""Check report forwarding against the selected irspec style and its public macro."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from check_irspec_path import recorded_styles


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "calibration"
WARNING = "Calibration figures need irspec 0.6.3 or later."


@unittest.skipUnless(all(shutil.which(tool) for tool in
                         ("lualatex", "kpsewhich", "pdftotext", "pdftoppm")),
                     "needs LuaLaTeX and Poppler to check calibration figures")
class Calibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.irspec = Path(subprocess.check_output(["kpsewhich", "irspec.sty"],
                                                  text=True).strip()).resolve()

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)

    def build(self, name, source, irspec, *, measure=False, env=None):
        folder = self.scratch / name
        folder.mkdir()
        for csv in FIXTURE.glob("*.csv"):
            shutil.copyfile(csv, folder / csv.name)
        (folder / "report.tex").write_text(source, encoding="utf-8")
        command = ["lualatex", "-recorder", "-interaction=nonstopmode"]
        if not measure:
            command += ["-halt-on-error"]
        for _ in range(2 if measure else 1):
            run = subprocess.run(
                [*command, "report.tex"], cwd=folder, env=env,
                capture_output=True, text=True, timeout=90,
            )
            # \showthe can set the exit status even when a measured build succeeds.
            if run.returncode and (not measure or not (folder / "report.pdf").is_file()
                                   or re.search(r"^!", run.stdout, re.M)):
                self.fail(run.stdout[-5000:] + run.stderr[-1000:])
        log = (folder / "report.log").read_text(encoding="utf-8")
        self.assertNotRegex(log, r"(?m)^!")
        recorder = folder / "report.fls"
        self.assertEqual(recorded_styles(recorder, "nulabreport.sty"),
                         {ROOT / "package" / "nulabreport.sty"})
        self.assertEqual(recorded_styles(recorder, "irspec.sty"), {Path(irspec).resolve()})
        pdf = folder / "report.pdf"
        output = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
        return log, pdf, output

    def test_forwards_to_irspec_and_keeps_house_figures(self):
        source = (FIXTURE / "calibration.tex").read_text(encoding="utf-8")
        log, pdf, output = self.build("report", source, self.irspec, measure=True)
        self.assertEqual(log.count("CALIBRATION FLOAT HOOK"), 1)
        dims = re.findall(r"^> ([0-9.]+)pt\.", log, re.M)
        for actual, cm in zip(dims, (10, 5, 8, 4), strict=True):
            self.assertAlmostEqual(float(actual), cm * 72.27 / 2.54, delta=0.1)
        self.assertEqual(output.count("\f"), 1)
        for fragment in ("0.52", "0.12", "0.99", "Figure 1. Linear calibration.",
                         "Figure 2. Polynomial calibration.", "See Figure 1 and Figure 2."):
            self.assertIn(fragment, output)
        self.assertEqual(output.count("0.52"), 1)  # The second equation is off.

        # The same report with the native irspec macro is the rendering oracle.
        _, native_pdf, native_output = self.build(
            "native", source.replace(r"\labcalibration", r"\irspeccalibration"),
            self.irspec, measure=True,
        )
        self.assertEqual(output, native_output)
        render = ["pdftoppm", "-singlefile", "-r", "100"]
        self.assertTrue(
            subprocess.check_output([*render, str(pdf)]) ==
            subprocess.check_output([*render, str(native_pdf)]),
            "Forwarded calibration page differs from the native irspec page",
        )

    def test_older_style_warns_once_only_when_requested(self):
        older = self.scratch / "older"
        older.mkdir()
        style = older / "irspec.sty"
        # Keep the existing irspec interface but remove the calibration capability.
        source = self.irspec.read_text(encoding="utf-8")
        preamble, end = source.rsplit(r"\endinput", 1)
        style.write_text(
            preamble + r"\makeatletter\let\irspeccalibration\@undefined\makeatother"
            + "\n" + r"\endinput" + end,
            encoding="utf-8",
        )
        env = {**os.environ, "TEXINPUTS": f"{older}{os.pathsep}{os.environ.get('TEXINPUTS', '')}"}
        report = r"""
\documentclass{article}
\usepackage{nulabreport}
\labsetup{furniture=false}
\begin{document}
CALLS
\begin{figure}[H]
\centering\rule{1cm}{1cm}
\caption{Ordinary figure.}
\end{figure}
\end{document}
"""
        calls = r"""
{\labcalibration{missing.csv}{Skipped default placement.}}
\labcalibration[slope=1,intercept=0][none]{missing.csv}{Skipped inline placement.}
"""
        log, _, output = self.build("fallback", report.replace("CALLS", calls), style, env=env)
        quiet_log, _, quiet_output = self.build(
            "ordinary", report.replace("CALLS", ""), style, env=env,
        )
        self.assertEqual(log.count(WARNING), 1)
        self.assertIn("Update irspec and run irspec tex link", log)
        self.assertNotIn(WARNING, quiet_log)
        self.assertIn("Figure 1. Ordinary figure.", output)
        self.assertEqual(output, quiet_output)
