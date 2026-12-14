"""LaTeX regressions for the house style; build files stay in temporary storage.

Run with Python, optionally selecting a unittest method. These are direct
package tests, not substitutes for the smoke harness's pdfmd builds.
"""
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from check_irspec_path import STYLE, check_recorder, recorded_styles

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("lualatex") and shutil.which("pdftotext"),
                     "needs LuaLaTeX and Poppler")
class StyleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve()
        if ROOT in (parent, *parent.parents):
            raise ValueError("TMPDIR must be outside the checkout")
        tmp = tempfile.TemporaryDirectory(dir=parent, prefix="nulabreport-style-")
        cls.addClassCleanup(tmp.cleanup)
        cls.work = Path(tmp.name).resolve()
        lookup = subprocess.run(["kpsewhich", STYLE], capture_output=True, text=True, check=True)
        cls.irspec = Path(lookup.stdout.strip()).resolve(strict=True)
        latex = cls.work / "texmf-home/tex/latex/irspec"
        latex.mkdir(parents=True)
        (latex / STYLE).symlink_to(cls.irspec)
        for name in ("texmf-var", "texmf-config", "texmf-cache"):
            (cls.work / name).mkdir()

    def test_work_directory_is_outside_checkout(self):
        self.assertNotIn(ROOT, (self.work, *self.work.parents))

    def build(self, name, body, preamble="", options="", passes=1, setup="", files=None, expect_error=False):
        folder = self.work / name
        self.assertNotIn(ROOT, folder.resolve().parents)
        folder.mkdir(parents=True, exist_ok=True)
        for filename, content in (files or {}).items():
            (folder / filename).write_text(content, encoding="utf-8")
        package = Path(os.environ.get("STYLE_REGRESSION_PACKAGE", ROOT / "package/nulabreport.sty"))
        shutil.copyfile(package, folder / "nulabreport.sty")
        source = (r"\documentclass[12pt]{article}" + "\n" + preamble + "\n" +
                  rf"\usepackage[{options}]{{nulabreport}}" + "\n" +
                  setup + "\n" + r"\begin{document}" + "\n" + body + "\n" + r"\end{document}")
        (folder / "test.tex").write_text(source, encoding="utf-8")
        env = {**os.environ, "TEXINPUTS": os.pathsep.join((".", str(ROOT / "package/library"), str(ROOT / "package/assets"),
                                      str(ROOT / "vendor/chemfig"),
                                      os.environ.get("TEXINPUTS", ""))),
               # The checkout may be installed through a recursive TEXMFHOME
               # link; isolate it so builds cannot read each other's .aux files.
               "TEXMFHOME": str(self.work / "texmf-home"),
               "TEXMFVAR": str(self.work / "texmf-var"), "TEXMFCONFIG": str(self.work / "texmf-config"),
               "TEXMFCACHE": str(self.work / "texmf-cache"),
               "openout_any": "a",
               "XDG_CACHE_HOME": str(self.work / "cache")}
        for _ in range(passes):
            result = subprocess.run(["lualatex", "-recorder", "-interaction=nonstopmode",
                                     *([] if expect_error else ["-halt-on-error"]), "test.tex"],
                                    cwd=folder, env=env, capture_output=True, text=True, timeout=120)
            if expect_error:
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((folder / "test.pdf").exists(), (result.stdout + result.stderr)[-6000:])
            else:
                self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-6000:])
        record = folder / "test.fls"
        self.assertEqual(recorded_styles(record, "nulabreport.sty"), {folder / "nulabreport.sty"})
        check_recorder(record, self.irspec)
        return folder

    def text(self, folder):
        return subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-layout", str(folder / "test.pdf"), "-"],
                              env={**os.environ}, capture_output=True, encoding="utf-8", check=True).stdout

    def test_multicol_table_text_centring(self):
        # Exercise the text branch even on kernels whose array still uses maths.
        folder = self.build("text-centring", r"""
\makeatletter
\begingroup
\def\vcenter@text#1{\vbox{#1}}
\setbox\Lab@mcrows=\vbox{\hbox{Text probe}}
\hbox{\Lab@mccentre}
\endgroup
\makeatother""")
        self.assertIn("Text probe", self.text(folder))

    def test_multicol_table_new_array(self):
        folder = self.build("multicol-table", r"""
\begin{multicols}{2}
\LabMulticolTable{ll}{0}{}{Alpha & Beta\\}{}{}{}
\end{multicols}""")
        log = (folder / "test.log").read_text(encoding="utf-8")
        if re.search(r"LaTeX2e <([\d-]+)>", log)[1] < "2026-11-01":
            self.skipTest("needs LaTeX 2026-11-01 or newer for text-mode tabular")
        self.assertIn("Alpha Beta", " ".join(self.text(folder).split()))

    def test_wide_table_in_multicols_uses_the_full_width(self):
        # A `{.wide}` caption closes the columns, draws the table at the text width and reopens them.
        if not shutil.which("pandoc"):
            self.skipTest("needs Pandoc")
        columns = 8
        source = "\n".join((
            "```{=latex}", r"\begin{multicols}{2}",
            r"\noindent\makebox[\linewidth][s]{Leftedge\hfill Rightedge}\par", "```", "",
            "BeforeWide " + "text " * 20, "",
            "| " + " | ".join(f"Col{i}" for i in range(columns)) + " |",
            "|" + "---|" * columns,
            "| " + " | ".join(f"wcell{i}" for i in range(columns)) + " |", "",
            "Table: Wide table. {.wide}", "",
            "AfterWide " + "text " * 20, "",
            "```{=latex}", r"\end{multicols}", "```", ""))
        converted = subprocess.run(["pandoc", "-f", "markdown", "-t", "latex", "--lua-filter",
                                    str(ROOT / "package/metadata/nulabreport.lua")],
                                   input=source, capture_output=True, encoding="utf-8", check=True)
        folder = self.build("wide-table", converted.stdout)
        boxes = subprocess.run(["pdftotext", "-bbox", str(folder / "test.pdf"), "-"], capture_output=True,
                               encoding="utf-8", check=True).stdout
        words = {}
        for x0, y0, x1, y1, word in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', boxes):
            words.setdefault(word, tuple(float(v) for v in (x0, y0, x1, y1)))
        column = words["Rightedge"][2] - words["Leftedge"][0]
        table = [words[f"wcell{i}"] for i in range(columns)]
        self.assertGreater(max(w[2] for w in table) - min(w[0] for w in table), 1.5 * column, (table, column))
        self.assertGreater(max(w[2] for w in table), words["Rightedge"][2] + column / 2)
        self.assertLess(words["Leftedge"][1], words["Col0"][1])
        self.assertLess(words["Col0"][1], words["AfterWide"][1])
        self.assertEqual(self.text(folder).count("Table 1"), 1)

    def test_direct_compound_rows_warn_about_unknown_ids(self):
        commands = (
            ("chemicalstable", "chemical", "chem"),
            ("prelabphysicaltable", "prelabphysicalrow", "phys"),
            ("prelabhazardtable", "prelabhazardrow", "haz"),
        )
        body = []
        for environment, command, suffix in commands:
            body.extend((
                rf"\begin{{{environment}}}{{Direct rows}}",
                rf"\{command}{{x_{suffix}}}",
                rf"\{command}{{sample}}",
                rf"\{command}[form=Override]{{y-{suffix}}}",
                rf"\{command}[name=Edited]{{sample}}",
                rf"\end{{{environment}}}",
            ))
        folder = self.build("direct-compound-rows", "\n".join(body), options="prelab",
                            setup=r"\DeclareChemical{sample}{name=Sample,mm=12,mpbp={42 (dec.)},hazards=Test}")
        log = (folder / "test.log").read_text(encoding="utf-8")
        extracted = " ".join(self.text(folder).split())
        self.assertEqual(extracted.split().count("Edited"), 3)
        self.assertEqual(extracted.count("(dec.)"), 4)
        self.assertEqual(extracted.count("unknown chemical"), 6)
        for _, command, suffix in commands:
            for compound in (f"x_{suffix}", f"y-{suffix}"):
                with self.subTest(command=command, compound=compound):
                    self.assertIn(compound, extracted)
                    self.assertRegex(log, rf"Package nulabreport Warning: Unknown chemical `{compound}' in\s*"
                                          rf"\(nulabreport\)\s+\\{command}\b")

    def test_multiple_authors(self):
        for options in ("form", "prelab", "titlepage"):
            with self.subTest(options=options):
                folder = self.build("authors-" + options,
                                    r"\maketitle Body.",
                                    r"\title{Test}\author{Student One \and Student Two}\date{12 November 2026}",
                                    options)
                self.assertIn("Student One, Student Two", self.text(folder))
        folder = self.build("authors-empty", r"\maketitle Body.",
                            r"\title{Test}\author{}\date{12 November 2026}", "prelab")
        self.assertNotIn("November", self.text(folder))

    def test_prelab_byline_without_date(self):
        # pdfmd writes \date{} when the document has no `date:`: no dangling separator.
        folder = self.build("prelab-no-date", r"\maketitle Body.",
                            r"\title{Test}\author{A. Student}\date{}", "prelab")
        lines = [line.strip() for line in self.text(folder).splitlines()]
        self.assertIn("A. Student", lines)
        self.assertFalse([line for line in lines if "–" in line or "--" in line], lines)
        # the date is still printed after the author when there is one
        folder = self.build("prelab-with-date", r"\maketitle Body.",
                            r"\title{Test}\author{A. Student}\date{12 November 2026}", "prelab")
        self.assertRegex(self.text(folder), r"A\. Student\s+–\s+12")
        # neither field: only the title
        folder = self.build("prelab-no-byline", r"\maketitle Body.",
                            r"\title{Test}\author{}\date{}", "prelab")
        self.assertNotIn("–", self.text(folder))

    def test_titlepage_furniture(self):
        for setting in ("false", "true"):
            with self.subTest(setting=setting):
                folder = self.build("furniture-" + setting,
                                    r"\maketitle Body.",
                                    r"\title{Test}\author{}\date{}", "titlepage",
                                    setup=rf"\labsetup{{furniture={setting}}}")
                self.assertEqual("Department of Chemistry" in self.text(folder), setting == "true")

    def test_maths_font_selection(self):
        cases = (
            ("default", "", "", "STIXTwoMath"),
            ("before", r"\usepackage{amsmath,amssymb,unicode-math}\setmathfont{TeX Gyre Termes Math}", "", "TeXGyreTermesMath"),
            ("after", "", r"\setmathfont{TeX Gyre Termes Math}", "TeXGyreTermesMath"),
            ("override", r"\usepackage{amsmath,amssymb,unicode-math}\setmathfont{TeX Gyre Termes Math}",
             r"\labsetup{mathfont=STIX Two Math}", "STIXTwoMath"),
        )
        for name, preamble, setup, font in cases:
            with self.subTest(name=name):
                folder = self.build("maths-" + name, "$x+1$", preamble, setup=setup)
                fonts = subprocess.run(["pdffonts", str(folder / "test.pdf")], env={**os.environ},
                                       capture_output=True, encoding="utf-8", check=True).stdout
                self.assertIn(font, fonts)

    def test_section_numerals(self):
        folder = self.build("section-numerals", r"""
\tableofcontents
\section{Roman}\label{sec:roman}
\labsetup{secnumbers=arabic}
\section{Arabic}\label{sec:arabic}
\labsetup{headings=latex}
\section{Latex}\label{sec:latex}
\labsetup{headings=house}
\section{House}\label{sec:house}
\labsetup{secnumbers=none}
\section{Unnumbered}
Refs: \ref{sec:roman}, \ref{sec:arabic}, \ref{sec:latex}, \ref{sec:house}.
""", passes=2)
        aux = (folder / "test.aux").read_text(encoding="utf-8")
        toc = (folder / "test.toc").read_text(encoding="utf-8")
        for key, numeral in (("roman", "I"), ("arabic", "2"), ("latex", "3"), ("house", "IV")):
            self.assertIn(r"\newlabel{sec:" + key + "}{{" + numeral + "}", aux)
            self.assertIn(r"\numberline {" + numeral + "}", toc)
        self.assertIn("Refs: I, 2, 3, IV.", self.text(folder))
        self.assertIn(r"\contentsline {section}{Unnumbered}", toc)

    def test_instructor_lines(self):
        folder = self.build("instructor-lines", r"\maketitle Body.",
                            r"\title{Test}\author{}\date{}", "titlepage",
                            setup=r"\renewcommand{\LabInstructor}{Instructor One, Instructor Two}")
        lines = [line.strip() for line in self.text(folder).splitlines()]
        self.assertIn("Instructor One", lines)
        self.assertIn("Instructor Two", lines)

    def test_explicit_display_environments(self):
        folder = self.build("display-environments", r"""
\[\begin{aligned}a&=\hspace{2\linewidth}b\end{aligned}\]
\[\begin{gathered}c=\hspace{2\linewidth}d\end{gathered}\]
\[x=\hspace{2\linewidth}y=z\]
\[\left( x=\hspace{2\linewidth}y \right)\]
""", setup=r"""
\ExplSyntaxOn
\cs_new_eq:NN \reg_original_split:n \__lab_dsp_broken:n
\cs_set_protected:Npn \__lab_dsp_broken:n #1
  { \typeout{REG-AUTO-SPLIT} \reg_original_split:n {#1} }
\ExplSyntaxOff
""")
        log = (folder / "test.log").read_text(encoding="utf-8")
        self.assertEqual(log.count("REG-AUTO-SPLIT"), 1)

    def test_plot_caption_setup(self):
        folder = self.build(
            "plot-caption-setup",
            r"\irspectrum{trace.csv}{Transmittance \%}{}{Configured caption.}",
            setup=r"""
\DeclareCaptionFont{skipprobe}{\typeout{CAPTION-SKIPS \the\abovecaptionskip/\the\belowcaptionskip}}
\labsetup{captionskip=3pt, caption above skip=10pt, caption below skip=0pt,
          caption look=plain, caption style={font+=skipprobe}}
""",
            files={"trace.csv": "wavenumber,transmittance\n4000,90\n2000,60\n500,90\n"},
        )
        log = (folder / "test.log").read_text(encoding="utf-8")
        self.assertIn("CAPTION-SKIPS 10.0pt/0.0pt", log)
        self.assertIn("Figure 1: Configured caption.", self.text(folder))

    def test_saved_page_bare_captions(self):
        panels = r"\irpanel{trace.csv}{}{}\irpanel{trace.csv}{}{}"
        folder = self.build("saved-page-captions", r"""
\makeatletter\gdef\irspec@barefootertext{TEXTCAPTION}\makeatother
ANCHOR.
\irspectrumpage{""" + panels + r"""}{NEXTCAPTION}
\irspectrumpage[][previous]{""" + panels + r"""}{PREVIOUSCAPTION}
""", setup=r"\labsetup{furniture=false,captions=bare}",
                            files={"trace.csv": "wavenumber,transmittance\n4000,90\n2000,60\n500,90\n"})
        pages = [page for page in self.text(folder).split("\f") if page.strip()]
        self.assertEqual(len(pages), 3)
        for page, caption in zip(pages, ("PREVIOUSCAPTION", "TEXTCAPTION", "NEXTCAPTION")):
            self.assertIn(caption, page)
            for other in ("PREVIOUSCAPTION", "TEXTCAPTION", "NEXTCAPTION"):
                if other != caption:
                    self.assertNotIn(other, page)
        self.assertIn("ANCHOR", pages[1])

    def test_default_logo_file_name_is_not_empty(self):
        # v2.3.11: \ifx\LabLogoOverride\@empty is false for a \newcommand (\long) macro in the 2023-11-01 kernel, so the page
        # header's \includegraphics got an empty file name and every default build stopped at \end{document}.
        folder = self.build("default-logo", "Body.")
        self.assertTrue((folder / "test.pdf").exists())
        self.build("logo-override", "Body.", setup=r"\renewcommand{\LabLogoOverride}{nu-logo-gold}")

    def test_datenorm_settings_are_read(self):
        # v2.3.11: \tl_if_eq:NnTF on the \newcommand/\renewcommand macro \Lab@datenorm is false for a \long macro in the
        # 2023-11-01 kernel, so every setting but auto printed the numeric date.
        shown = {}
        for mode in ("auto", "false", "long", "numeric"):
            folder = self.build("datenorm-" + mode, r"\maketitle Body.", r"\author{A. Student}\title{T}\date{17 September 2026}",
                                options="qca", setup=r"\labsetup{datenorm=" + mode + "}")
            shown[mode] = " ".join(self.text(folder).split())
        self.assertIn("17 September 2026", shown["false"])
        self.assertNotIn("17.09.2026", shown["false"])
        for mode in ("auto", "numeric"):
            self.assertIn("17.09.2026", shown[mode])
        self.assertNotIn("17.09.2026", shown["long"])

    def test_repacked_box_with_kern_at_a_hyphen(self):
        # v2.3.13: \makebox unpacks its content, so babel 24.1's bidi pass met break points already holding a kern (TeX Gyre
        # Termes kerns before the second hyphen) and died at babel-bidi-basic.lua:157. Both ways babel gets loaded: by the
        # package itself, and before it as pandoc's template does.
        for name, preamble in (("own", ""), ("pandoc", r"\usepackage{fontspec}\usepackage[bidi=basic,shorthands=off]{babel}" + "\n" +
                                                       r"\providecommand{\tightlist}{}")):
            with self.subTest(babel=name):
                folder = self.build("repacked-" + name, r"\makebox[4in][l]{side-by-side}", preamble, options="qca",
                                    setup=r"\setmainfont{TeX Gyre Termes}")
                self.assertIn("side-by-side", self.text(folder))

    def test_plot_cache_font_context(self):
        font_probe = r"""
\makeatletter
\newcommand{\regfont}{\typeout{REGFONT=\f@encoding|\f@family|\f@series|\f@shape}}
\makeatother
"""
        plot = r"\regfont\irspectrum[][none]{trace.csv}{Transmittance \%}{}{}"
        body = "\n".join("{" + font + plot + "}\n" for font in
                         ("", r"\sffamily ", r"\bfseries ", r"\itshape "))
        folder = self.build("plot-fonts", body, r"\def\LabPlotCacheDir{missing/}",
                            setup=font_probe,
                            files={"trace.csv": "wavenumber,transmittance\n4000,90\n2000,60\n500,90\n"})
        requests = [line.split("@@|@@") for line in
                    (folder / "test.plotreq").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(requests), 4)
        self.assertEqual(len({request[0] for request in requests}), 4)
        expected = re.findall(r"REGFONT=(.*)", (folder / "test.log").read_text(encoding="utf-8"))
        replay = "\n".join(r"\begingroup\ExplSyntaxOn" + "\n" + request[3] + "\n" +
                           r"\ExplSyntaxOff\regfont Font.\par\endgroup" for request in requests)
        replay_folder = self.build("plot-font-replay", replay, setup=font_probe)
        actual = re.findall(r"REGFONT=(.*)", (replay_folder / "test.log").read_text(encoding="utf-8"))
        self.assertEqual(actual, expected)

    def test_empty_overlay_palette(self):
        probe = r"""
\makeatletter
\let\regpick\irspec@ovpick
\renewcommand{\irspec@ovpick}[1]{\regpick{#1}\typeout{REGCOLOUR=\irspec@tc}}
\makeatother
"""
        for own_colours in (True, False):
            with self.subTest(own_colours=own_colours):
                second = "trace color=green" if own_colours else ""
                body = (r"\irspectrumoverlay[overlay colors={}][none]{"
                        r"\irpanel{trace.csv}{trace color=blue}{}"
                        r"\irpanel{trace.csv}{" + second + "}{} }{}")
                folder = self.build("empty-palette-" + str(own_colours), body, setup=probe,
                                    files={"trace.csv": "wavenumber,transmittance\n4000,90\n2000,60\n500,90\n"},
                                    expect_error=not own_colours)
                log = (folder / "test.log").read_text(encoding="utf-8")
                self.assertEqual(re.findall(r"REGCOLOUR=(.*)", log),
                                 ["blue", "green" if own_colours else "nuirred"])
                if own_colours:
                    self.assertNotIn("overlay-palette-short", log)
                    self.assertNotIn("Package irspec Warning", log)
                else:
                    self.assertIn("Empty `overlay colors' palette", " ".join(log.split()))
                    self.assertNotIn("Division by zero", log)


if __name__ == "__main__":
    unittest.main()
