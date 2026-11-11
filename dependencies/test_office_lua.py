"""Regression tests for office/nulabreport-office.lua and nulabreport.lua, through a real pdfmd build to .docx.

Each test writes a small synthetic report into a temporary folder, runs `pdfmd report.md -o report.docx` with pdfmd's
configuration, cache and data folders pointed at that folder, and reads word/document.xml. Skipped when pdfmd or
Pandoc is not on PATH.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent.parent


def available():
    return shutil.which("pdfmd") is not None and shutil.which("pandoc") is not None


def build_docx(markdown, option="orgchem", extra_preamble=""):
    """Build `markdown` to .docx beside a one-line preamble; return the text of word/document.xml."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        (work / "preamble.tex").write_text(
            "\\usepackage[%s]{nulabreport}\n%s\n" % (option, extra_preamble), encoding="utf-8")
        (work / "report.md").write_text(markdown, encoding="utf-8")
        env = {**os.environ, "PDFMD_CONFIG": "",
               "XDG_CONFIG_HOME": str(Path(tmp) / "cfg"), "XDG_CACHE_HOME": str(Path(tmp) / "cache"),
               "XDG_DATA_HOME": str(Path(tmp) / "data")}
        result = subprocess.run(["pdfmd", "report.md", "-o", "report.docx"], cwd=work, env=env,
                                capture_output=True, text=True, timeout=300)
        if result.returncode != 0 or not (work / "report.docx").exists():
            raise AssertionError(result.stdout + result.stderr)
        with zipfile.ZipFile(work / "report.docx") as z:
            return z.read("word/document.xml").decode("utf-8")


def text_of(document_xml):
    """The paragraphs' text, one per line (tags dropped, no-break spaces kept as they are)."""
    paragraphs = re.findall(r"<w:p[ >].*?</w:p>", document_xml, flags=re.S)
    return ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paragraphs]


FRONT = '---\ntitle: "T"\nauthor: "Student"\ndate: "01.09.2026"\nexperiment: 9\n---\n\n'


@unittest.skipUnless(available(), "pdfmd and pandoc are needed")
class OfficeCaptionTests(unittest.TestCase):
    def test_standalone_captions_continue_the_table_numbering(self):
        md = FRONT + (
            "# Results\n\n"
            "| a | b |\n|---|---|\n| 1 | 2 |\n\n"
            "Table: First table.\n\n"
            "\\LabCaptionBegin{table} Second, standalone. \\LabCaptionEnd\n\n"
            "| c | d |\n|---|---|\n| 3 | 4 |\n\n"
            "Table: Third table.\n\n"
            "\\LabCaptionBegin{figure} A figure. \\LabCaptionEnd\n\n"
            "\\LabCaptionBegin{table} Fourth, standalone. \\LabCaptionEnd\n")
        lines = text_of(build_docx(md))
        captions = [line.replace("\u00a0", " ") for line in lines if re.match(r"(Table|Figure)\u00a0\d", line)]
        self.assertEqual(captions, ["Table 1. First table.", "Table 2. Second, standalone.",
                                    "Table 3. Third table.", "Figure 1. A figure.",
                                    "Table 4. Fourth, standalone."])


@unittest.skipUnless(available(), "pdfmd and pandoc are needed")
class OfficeBiochemTests(unittest.TestCase):
    MD = ('---\ntitle: "Plasmid DNA"\nauthor: "Student"\nstudentid: "20123456"\ndate: "01.09.2026"\n---\n\n'
          "# Introduction\n\nText.\n\n## Theory\n\nMore.\n\n# 2. Methods\n\nText.\n")

    def test_biochem_form_and_arabic_headings(self):
        xml = build_docx(self.MD, option="biochem")
        lines = [line.replace("\u00a0", " ") for line in text_of(xml)]
        self.assertTrue(any(line == "Name: StudentID: 20123456" for line in lines), lines)
        self.assertNotIn("Experiment No.", "".join(lines))
        self.assertIn("1.  INTRODUCTION", lines)
        self.assertIn("1.1 Theory:", lines)
        self.assertIn("2. METHODS", lines)         # numbered by hand: not numbered twice
        self.assertFalse(any(re.match(r"[IVX]+\.", line) for line in lines), lines)
        self.assertIn('w:val="left" w:pos="', xml)  # the ID sits at its tab stop

    def test_other_courses_keep_roman_headings(self):
        lines = [line.replace("\u00a0", " ") for line in text_of(build_docx(self.MD, option="orgchem"))]
        self.assertIn("I.  INTRODUCTION", lines)


@unittest.skipUnless(available(), "pdfmd and pandoc are needed")
class OfficeAuthorTests(unittest.TestCase):
    MD = '---\ntitle: "T"\nauthor: [Alice, Bob]\ndate: "01.09.2026"\nexperiment: 3\n---\n\n# Intro\n\nText.\n'

    def test_form_joins_authors_with_a_comma(self):
        lines = text_of(build_docx(self.MD))
        self.assertIn("Alice, Bob", lines)

    def test_cover_lists_each_author(self):
        lines = text_of(build_docx(self.MD, option="titlepage,orgchem"))
        self.assertIn("Alice", lines)
        self.assertIn("Bob", lines)
        self.assertNotIn("AliceBob", lines)


@unittest.skipUnless(available(), "pdfmd and pandoc are needed")
class OfficeUnknownsTests(unittest.TestCase):
    HEAD = '---\ntitle: "T"\nauthor: "Student"\ndate: "01.09.2026"\nexperiment: 3\n%s\n---\n\n# Intro\n\nText.\n'

    def cover_lines(self, extra):
        return text_of(build_docx(self.HEAD % extra, option="titlepage,orgchem"))

    def test_unknowns_alias_reaches_the_cover(self):
        self.assertIn("Unknowns: 12, 34", self.cover_lines('unknowns: "12, 34"'))

    def test_unknown_still_works_and_unknowns_wins_when_both_are_given(self):
        self.assertIn("Unknown: 7", self.cover_lines('unknown: "7"'))
        self.assertIn("Unknowns: 12, 34", self.cover_lines('unknown: "7"\nunknowns: "12, 34"'))


def build_tex(markdown):
    """Build `markdown` to LaTeX through pdfmd with the package's own filter and metadata beside it; return the .tex."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        for name in ("nulabreport.sty", "nulabreport.lua", "nulabreport-pdfmd.yaml", "metadata.yaml", "chemicals.tex",
                     "nu-labreport.csl", "nulab.bib"):
            shutil.copy(ROOT / name, work / name)
        (work / "preamble.tex").write_text("\\usepackage[orgchem]{nulabreport}\n", encoding="utf-8")
        (work / "report.md").write_text(markdown, encoding="utf-8")
        env = {**os.environ, "PDFMD_CONFIG": "",
               "XDG_CONFIG_HOME": str(Path(tmp) / "cfg"), "XDG_CACHE_HOME": str(Path(tmp) / "cache"),
               "XDG_DATA_HOME": str(Path(tmp) / "data")}
        result = subprocess.run(["pdfmd", "report.md", "-o", "report.tex"], cwd=work, env=env,
                                capture_output=True, text=True, timeout=300)
        if result.returncode != 0 or not (work / "report.tex").exists():
            raise AssertionError(result.stdout + result.stderr)
        return (work / "report.tex").read_text(encoding="utf-8")


@unittest.skipUnless(available(), "pdfmd and pandoc are needed")
class GridWidthTests(unittest.TestCase):
    # `column-widths: keep` leaves the widths Pandoc read from the source: for a short grid table they sum to far
    # less than 1 (dashes against the 72-column default)
    def widths(self, rule):
        md = ('---\ntitle: "T"\nauthor: "S"\ntablestyle: grid\npdfmd-options:\n  column-widths: keep\n---\n\n'
              "# Results\n\n" + rule[0] + "\n| a | b |\n" + rule[1] + "\n| 1 | 2 |\n" + rule[0] + "\n\nTable: Short.\n")
        spec = re.search(r"\\begin\{labtabular\}\[[a-z]\]\{([^\n]*)\}", build_tex(md))
        self.assertTrue(spec, "no labtabular found")
        return [float(w) for w in re.findall(r"([0-9.]+)\\LabTblW", spec.group(1))]

    def test_short_grid_table_fills_the_width(self):
        widths = self.widths(("+-------+-------+", "+=======+=======+"))
        self.assertEqual(len(widths), 2)
        self.assertAlmostEqual(sum(widths), 1.0, places=3)
        self.assertAlmostEqual(widths[0], widths[1], places=3)

    def test_proportions_are_kept(self):
        widths = self.widths(("+------+----------+", "+======+==========+"))
        self.assertAlmostEqual(sum(widths), 1.0, places=3)
        self.assertAlmostEqual(widths[0] / widths[1], 7 / 11, places=3)


if __name__ == "__main__":
    unittest.main()
