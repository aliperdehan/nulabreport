"""Regression tests for the package's Office and table filters through a real pdfmd DOCX build.

Each test writes a small synthetic report into a temporary folder, runs `pdfmd report.md -o report.docx` with pdfmd's
configuration, cache and data folders pointed at that folder, and reads the Word XML.
PDFMD_TEST_COMMAND can select a development launcher (e.g. `python3 /path/to/scripts/pdfmd`).
The DOCX builds use the report-local preamble route and find the checkout's Office profile through an isolated TeX tree.
"""
import os
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "package"
METADATA = PACKAGE / "metadata"
LIBRARY = PACKAGE / "library"
PDFMD = shlex.split(os.environ.get("PDFMD_TEST_COMMAND", "pdfmd"))


def available():
    return bool(PDFMD) and shutil.which(PDFMD[0]) is not None and shutil.which("pandoc") is not None


def docx_available():
    return available() and shutil.which("kpsewhich") is not None


def build_docx(markdown, option="orgchem", extra_preamble="", parts=False):
    """Build using this checkout's package/office files; optionally return every archive part."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        lookup = subprocess.run(["kpsewhich", "irspec.sty"], cwd=work, capture_output=True, text=True, check=False)
        if lookup.returncode != 0 or not lookup.stdout.strip():
            raise unittest.SkipTest("TeX could not find irspec.sty. Set TEXMFHOME to the selected scratch TeX tree.")
        texmf = Path(tmp) / "texmf"
        latex = texmf / "tex/latex"
        latex.mkdir(parents=True)
        # pdfmd automatically loads Office profiles from the TeX tree. A profile
        # copied beside the report is treated as a project profile and needs permission.
        (latex / "nulabreport").symlink_to(PACKAGE, target_is_directory=True)
        (latex / "irspec").symlink_to(Path(lookup.stdout.strip()).resolve().parent, target_is_directory=True)
        (work / "preamble.tex").write_text(
            "\\usepackage[%s]{nulabreport}\n%s\n" % (option, extra_preamble), encoding="utf-8")
        (work / "report.md").write_text(markdown, encoding="utf-8")
        env = {**os.environ, "PDFMD_CONFIG": "off", "PDFMD_NO_PROMPT": "1",
               "TEXMFHOME": str(texmf),
               "TEXMFVAR": str(Path(tmp) / "texmfvar"),
               "TEXMFCONFIG": str(Path(tmp) / "texmf-config"),
               "TEXMFCACHE": str(Path(tmp) / "texmf-cache"),
               "XDG_CONFIG_HOME": str(Path(tmp) / "cfg"), "XDG_CACHE_HOME": str(Path(tmp) / "cache"),
               "XDG_DATA_HOME": str(Path(tmp) / "data")}
        result = subprocess.run([*PDFMD, "report.md", "-o", "report.docx", "--no-cache"], cwd=work, env=env,
                                capture_output=True, text=True, timeout=300)
        if result.returncode != 0 or not (work / "report.docx").exists():
            raise AssertionError(result.stdout + result.stderr)
        with zipfile.ZipFile(work / "report.docx") as z:
            if parts:
                return {name: z.read(name) for name in z.namelist()}
            return z.read("word/document.xml").decode("utf-8")


def text_of(document_xml):
    """The paragraphs' text, one per line (tags dropped, no-break spaces kept as they are)."""
    paragraphs = re.findall(r"<w:p[ >].*?</w:p>", document_xml, flags=re.S)
    return ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paragraphs]


FRONT = '---\ntitle: "T"\nauthor: "Student"\ndate: "01.09.2026"\nexperiment: 9\n---\n\n'


@unittest.skipUnless(docx_available(), "pdfmd, pandoc and kpsewhich are needed")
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


@unittest.skipUnless(docx_available(), "pdfmd, pandoc and kpsewhich are needed")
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


W = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


@unittest.skipUnless(docx_available(), "pdfmd, pandoc and kpsewhich are needed")
class OfficeRunningHeadTests(unittest.TestCase):
    def test_biochem_header_in_built_word_file(self):
        for extra, expected, font in (
            ('term: "Summer 2030"\nperformed: "25.12.2026"', "CHEM341L Summer 2030", "Algerian"),
            ('performed: "26.12.2026"', "CHEM341L Spring 2027", "Algerian"),
            ("", "CHEM341L Fall 2026", "Algerian"),
            ('course: "BIO & < Lab >"\nheadfont: "Bodoni 72 Smallcaps"', "BIO & < Lab > Fall 2026", "Bodoni 72 Smallcaps"),
        ):
            with self.subTest(expected=expected):
                md = FRONT.replace("---\n\n", extra + "\nstudentid: '123'\n---\n\n") + "# Intro\n\nText.\n"
                parts = build_docx(md, option="biochem", parts=True)
                # Pandoc renumbers header1.xml in the reference to header1.xml in the output.
                header = ET.fromstring(parts["word/header1.xml"])
                self.assertEqual("".join(header.itertext()), expected)
                self.assertEqual(header.find("w:p/w:pPr/w:jc", W).get(f"{{{W['w']}}}val"), "right")
                rpr = header.find("w:p/w:r/w:rPr", W)
                self.assertEqual(rpr.find("w:sz", W).get(f"{{{W['w']}}}val"), "28")
                self.assertEqual(rpr.find("w:rFonts", W).get(f"{{{W['w']}}}ascii"), font)
                self.assertIsNotNone(rpr.find("w:b", W))
                self.assertIsNotNone(rpr.find("w:i", W))
                self.assertIsNone(header.find(".//w:drawing", W))
                self.assertNotIn(b"NULAB-", parts["word/header1.xml"])
                document = ET.fromstring(parts["word/document.xml"])
                reference = document.find(".//w:sectPr/w:headerReference", W)
                self.assertEqual(reference.get(f"{{{W['w']}}}type"), "default")
                rid = reference.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                relationships = ET.fromstring(parts["word/_rels/document.xml.rels"])
                self.assertEqual(next(r.get("Target") for r in relationships if r.get("Id") == rid), "header1.xml")

    def test_other_courses_keep_the_letterhead(self):
        with zipfile.ZipFile(PACKAGE / "office/nulabreport-reference.dotx") as z:
            original = z.read("word/header1.xml")
        for option, kicker in (("orgchem", "Organic Chemistry Laboratory Report"),
                               ("genchem", "General Chemistry Laboratory Report")):
            with self.subTest(option=option):
                parts = build_docx(FRONT + "# Intro\n\nText.\n", option=option, parts=True)
                self.assertEqual(parts["word/header1.xml"], original)
                header = ET.fromstring(parts["word/header1.xml"])
                self.assertEqual("".join(header.itertext()), "")  # image-only letterhead
                self.assertIsNotNone(header.find(".//w:drawing", W))
                self.assertIn(kicker, "".join(ET.fromstring(parts["word/footer1.xml"]).itertext()))


class BiochemReferenceTests(unittest.TestCase):
    def test_only_header_differs_and_generator_reproduces_it(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("biochem_reference", ROOT / "scripts/make-biochem-reference.py")
        generator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(generator)
        source = PACKAGE / "office/nulabreport-reference.dotx"
        target = PACKAGE / "office/nulabreport-biochem-reference.dotx"
        with zipfile.ZipFile(source) as a, zipfile.ZipFile(target) as b:
            self.assertEqual(a.namelist(), b.namelist())
            self.assertEqual([name for name in a.namelist() if a.read(name) != b.read(name)], ["word/header1.xml"])
        with tempfile.TemporaryDirectory() as tmp:
            regenerated = Path(tmp) / "reference.dotx"
            generator.build(source, regenerated)
            self.assertEqual(target.read_bytes(), regenerated.read_bytes())


@unittest.skipUnless(shutil.which("pandoc"), "pandoc is needed")
class OfficeTermTests(unittest.TestCase):
    def test_pdf_date_spellings_and_term_boundaries(self):
        # Date spellings from smoke-test.sh's LaTeX probe, plus every month end
        # and seven days either side of the registrar's three midpoints (v1.30.2).
        cases = [(value, expected) for value, expected in (
            ("15.09.2026 and 22.09.2026", "Fall 2026"), ("17 September 2026", "Fall 2026"),
            ("20 and 27 August, and 3 and 10 September 2026", "Fall 2026"),
            ("30.12.2026 and 05.01.2027", "Spring 2027"), ("17-24.09.2026", "Fall 2026"),
            ("September 17, 2026", "Fall 2026"), ("Fall 2026", ""), ("17/09/2026", ""),
            ("15th and 22nd September 2026", "Fall 2026"), ("2026-05-20", "Summer 2026"),
            ("19-05-2026", "Spring 2026"), ("4–5 Aug. 2026", "Summer 2026"),
            ("25 and 26 DEC 2026", "Fall 2026"), ("TBD", ""), ("01.13.2026", ""),
            ("00.09.2026", ""), ("17 September", ""), ("17.09.2026 -", ""),
            ("17 September 2026 prose", ""),
            ("21sh September 2026", ""), ("20Mayand27June2026", "Summer 2026"),
        )]
        import datetime as dt
        for month in range(1, 13):
            last = (dt.date(2026 + (month == 12), month % 12 + 1, 1) - dt.timedelta(days=1)).day
            for day in (1, last):
                season = ("Spring 2027" if month == 12 and day >= 26 else
                          "Fall 2026" if (month, day) >= (8, 5) else
                          "Summer 2026" if (month, day) >= (5, 20) else "Spring 2026")
                cases.append((f"{day:02}.{month:02}.2026", season))
        for month, day, before, after in ((5, 20, "Spring 2026", "Summer 2026"),
                                         (8, 5, "Summer 2026", "Fall 2026"),
                                         (12, 26, "Fall 2026", "Spring 2027")):
            for offset in range(-7, 8):
                date = dt.date(2026, month, day) + dt.timedelta(days=offset)
                cases.append((date.strftime("%d.%m.%Y"), before if offset < 0 else after))
        today = dt.date.today()
        md = today.month * 100 + today.day
        current = (f"Spring {today.year + 1}" if md >= 1226 else
                   f"Fall {today.year}" if md >= 805 else f"Summer {today.year}" if md >= 520 else f"Spring {today.year}")
        cases.append((r"\today", current))
        with tempfile.TemporaryDirectory() as tmp:
            wrapper = Path(tmp) / "probe.lua"
            wrapper.write_text('local profile = dofile(' + json.dumps(str(PACKAGE / "office/nulabreport-office.lua")) + ')\n' + r'''
function Pandoc(doc)
  local results = {}
  for _, value in ipairs(doc.meta.cases) do
    local report = pandoc.Pandoc({}, {performed=value, studentid="123"})
    report = profile.pandoc(report, {
      preamble=function() return "\\usepackage[biochem]{nulabreport}" end,
      labels=function() return {} end,
      warn=function() end})
    results[#results+1] = report.meta["nulab-running-head"]
  end
  doc.meta.results = pandoc.MetaList(results)
  return doc
end
''', encoding="utf-8")
            source = "---\ncases: " + json.dumps([case[0] for case in cases]) + "\n---\n"
            result = subprocess.run(["pandoc", "-f", "markdown", "-t", "json", "--lua-filter", str(wrapper)],
                                    input=source, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        values = json.loads(result.stdout)["meta"]["results"]["c"]
        for (date, term), value in zip(cases, values):
            with self.subTest(date=date):
                self.assertEqual(value["c"], "CHEM341L" + (" " + term if term else ""))
        self.assertEqual(len(values), len(cases))


@unittest.skipUnless(docx_available(), "pdfmd, pandoc and kpsewhich are needed")
class OfficeAuthorTests(unittest.TestCase):
    MD = '---\ntitle: "T"\nauthor: [Alice, Bob]\ndate: "01.09.2026"\nexperiment: 3\n---\n\n# Intro\n\nText.\n'

    def test_form_joins_authors_with_a_comma(self):
        lines = text_of(build_docx(self.MD))
        self.assertIn("Alice, Bob", lines)

    def test_cover_lists_each_author(self):
        lines = text_of(build_docx(self.MD, option="titlepage,orgchem"))
        self.assertIn("LABORATORY REPORT #3", lines)
        self.assertIn("Alice", lines)
        self.assertIn("Bob", lines)
        self.assertNotIn("AliceBob", lines)


@unittest.skipUnless(docx_available(), "pdfmd, pandoc and kpsewhich are needed")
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
        for source in (PACKAGE / "nulabreport.sty", PACKAGE / "nulabreport.kit",
                       METADATA / "nulabreport.lua", METADATA / "metadata.yaml", METADATA / "nu-labreport.csl",
                       LIBRARY / "chemicals.tex", LIBRARY / "nulab.bib"):
            shutil.copy(source, work)
        (work / "preamble.tex").write_text("\\usepackage[orgchem]{nulabreport}\n", encoding="utf-8")
        (work / "report.md").write_text(markdown, encoding="utf-8")
        env = {**os.environ, "PDFMD_CONFIG": "off", "PDFMD_NO_PROMPT": "1",
               "TEXMFVAR": str(Path(tmp) / "texmfvar"),
               "XDG_CONFIG_HOME": str(Path(tmp) / "cfg"), "XDG_CACHE_HOME": str(Path(tmp) / "cache"),
               "XDG_DATA_HOME": str(Path(tmp) / "data")}
        result = subprocess.run([*PDFMD, "report.md", "-o", "report.tex", "--no-cache"], cwd=work, env=env,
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
