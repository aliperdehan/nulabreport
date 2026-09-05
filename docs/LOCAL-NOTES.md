# Local notes — Ali's setup

**This file is not part of the package.** It holds everything specific to one
machine and one person: paths, course folders, decisions still open, and how the
AI sessions that help develop this should behave. Delete it (and `CLAUDE.md`)
before sharing the folder with anyone; nothing else in the package refers to it.

---

## Paths on this machine

| Path | What it is |
|---|---|
| `~/dev/tex/nulabreport/` | this package — the single source of truth |
| `~/Library/texmf/tex/latex/nulabreport` | symlink to the above, created by `install.sh` |
| `~/.local/share/pandoc/csl/nu-labreport.csl` | symlink, so `csl:` resolves |
| `~/dev/python-projects/pdfmd.py` | the markdown→PDF wrapper, patched for this pipeline |
| `.../Fall26/CHEM212L/labreports/` | current course folder |
| `.../Summer26/CHEM211L/labreports/` | last term — finished coursework, and `pdf/` is the measurement ground truth. Do not modify. |

## Course settings in use

| Course | Options |
|---|---|
| CHEM212L | `\usepackage[orgchem]{nulabreport}` — layout not yet decided, see below |
| CHEM220L | `qca`; the strapline is our own design, no instructor template exists |
| CHEM341L | `biochem`; the form is issued per report, so nothing is hardcoded |

## Open threads

- **Which layout to standardise on.** `form` (the Word convention, default) and
  `titlepage` (the LaTeX-user convention) are both accepted. Ask the instructor
  and then stay with one per course — mixing them between reports of the same
  course is what would look careless.
- **Preferred engine.** The package builds identically under lualatex, xelatex
  and pdflatex; the smoke test proves it on every run. If lualatex keeps being
  fragile, `pdfmd -e xelatex report.md` pins the engine, and pdfmd's
  `PDF_ENGINES` tuple sets the fallback order if it should change permanently.
- **`dependencies/fonts/` is empty.** Copy STIX Two Text and STIX Two Math into
  it so sandbox builds are pixel-identical; see `dependencies/README.md`.
- **Not yet compiled on this Mac.** As of v1.4.0 everything has been verified in
  a Linux container only.

## Notes for AI sessions helping with this

The full guide is `CLAUDE.md` in this folder — read that first. In short:

- **Fix the rule, never the report.** If a report looks wrong, change the
  package and rebuild everything.
- **Measure, do not guess.** The reference material is the departmental `.dotx`
  XML and the graded PDFs in the CHEM211L folder. Render at 300 dpi, scan
  pixels, convert with `inches = px / 300`. Every constant in the style carries
  its source in a comment — keep that current.
- **Run `dependencies/smoke-test.sh` before showing anything.** Then look at the
  rendered PNG as well; the exit code is not the same as it looking right.
- **The package formats; it does not write.** The science, the data and the
  discussion are Ali's, and he needs to be able to explain how every part of a
  report was produced.
