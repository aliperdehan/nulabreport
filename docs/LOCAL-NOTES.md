# Local notes — the author's setup

**This file is not part of the package.** It holds everything specific to one
machine and one person: paths, course folders, decisions still open, and how the
AI sessions that help develop this should behave. Delete it (and `CLAUDE.md`)
before sharing the folder with anyone; nothing else in the package refers to it.

---

## Paths on this machine

| Path | What it is |
|---|---|
| `~/dev/tex/nulabreport/` | this package — the single source of truth |
| `~/Library/texmf/tex/latex/nulabreport` | symlink to the above, created by `scripts/install.sh` |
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

- **IR spectra: resolved (v1.5.0).** pgfplots reads the `.SPA` parser's CSV
  directly — `\irspectrum` for one spectrum, `\irspectrumcompare` for a
  stacked, independent-y-scale comparison. No R, no tikzDevice, no external
  plotting step. See `nulabreport-manual.tex` \S4.6 and `nulabreport.sty`
  \S15.
- **Which layout to standardise on.** `form` (the Word convention, default) and
  `titlepage` (the LaTeX-user convention) are both accepted. Ask the instructor
  and then stay with one per course — mixing them between reports of the same
  course is what would look careless.
- **Preferred engine.** The package builds identically under lualatex, xelatex
  and pdflatex; the smoke test proves it on every run. If lualatex keeps being
  fragile, `pdfmd -e xelatex report.md` pins the engine, and pdfmd's
  `PDF_ENGINES` tuple sets the fallback order if it should change permanently.
- **Fonts: resolved (2026-09-08).** `dependencies/vendor/fonts/` carries the
  full STIX Two Text + Math family; `setup-sandbox.sh` installs it
  automatically. See `dependencies/README.md`.
- **Not yet compiled on this Mac.** As of v1.4.0 everything has been verified in
  a Linux container only.

## Starting a new report folder

What a fresh report folder (e.g. a new `LR*` under a course's `labreports/`)
actually needs, worked out the hard way on LR3 (2026-09-12, see
`CHANGELOG.md` v1.9.1):

- **Symlink, don't copy, these three** (they're read automatically — no
  metadata pointing at them is needed beyond their being present):
  `metadata.yaml`, `nulab.bib`, `nulabreport.lua`, all from
  `~/dev/tex/nulabreport/`.
- **`preamble.tex` is a real file, not a symlink** — it's the one
  per-course/per-report piece (`\usepackage[orgchem,titlepage]{nulabreport}`,
  `\LabCourse`, `\LabInstructor`, any `\labsetup{...}` overrides). Copy an
  existing report's `preamble.tex` in the same course and edit the diffs, or
  start from the package's own `preamble.tex` template.
  **It must read `\input{chemicals}` — bare, no `tex/` prefix.** That
  resolves through the `TEXMFHOME` symlink to the shared master
  `chemicals.tex`; the `tex/`-prefixed form expects a report-local fork that
  won't exist and fails the build (bit twice now — LR1-2 and LR3).
- **Nothing else needs to be staged for the package itself** —
  `chemicals.tex` and `nu-labreport.csl` are found automatically via the
  `TEXMFHOME`/pandoc-data symlinks `scripts/install.sh` set up; don't copy or link
  them into the report folder.
- **Bring whatever the report's own content references**, paths relative to
  the folder: raw data for `\irspectrum`/`\irspectrumcompare` (a
  `ir_unknowns/`-style folder of `.SPA`-derived CSVs), any `photos/`, and the
  markdown draft itself.
- **Writing `\irspectrum`/`\irspectrumcompare` (or any multi-argument raw
  LaTeX macro) directly in the markdown: wrap the whole call in a fenced raw
  block**, opening with a line of three backticks followed by `{=latex}` and
  closing with a plain three-backtick line — not bare. See `CLAUDE.md` for
  why the bare form silently corrupts past the first argument.
- Then: `pdfmd report.md` from inside the folder. `-e lualatex` (or
  `xelatex`/`pdflatex`) pins one engine when you want the real error instead
  of pdfmd's engine-fallback chain masking it behind a typst build that
  can't actually render this package's LaTeX.

## Notes for AI sessions helping with this

The full guide is `CLAUDE.md` in this folder — read that first. In short:

- **Fix the rule, never the report.** If a report looks wrong, change the
  package and rebuild everything.
- **Measure, do not guess.** The reference material is the departmental `.dotx`
  XML and the reference PDFs in the CHEM211L folder. Render at 300 dpi, scan
  pixels, convert with `inches = px / 300`. Every constant in the style carries
  its source in a comment — keep that current.
- **Run `dependencies/smoke-test.sh` before showing anything.** Then look at the
  rendered PNG as well; the exit code is not the same as it looking right.
- **The package formats; it does not write.** The science, the data and the
  discussion are the author's, and they need to be able to explain how every part of a
  report was produced.
