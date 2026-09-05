# Working on nulabreport — a guide for future Claude sessions

You are looking at Ali Perdekhan's lab-report house style: a LaTeX package plus
a pandoc filter that turn plain markdown into a PDF matching the Nazarbayev
University Department of Chemistry report format.

**Read `nulabreport-manual.pdf` before changing anything.** It documents every
macro, the provenance of every measurement, and the traps. This file is about
*how to work on it*; the manual is about what it does.

---

## 1. The one rule

**Fix the rule, never the report.** If a report comes out looking wrong, change
the package and rebuild everything. Nudging a single report's layout is the Word
habit this project exists to replace. Ali will tell you when something looks
wrong; your job is to find which rule produced it.

**And measure — never guess.** Every constant in `nulabreport.sty` carries the
measurement it came from in a comment beside it, from the departmental `.dotx`
XML or from a 300 dpi render of a graded report. If you change one, change the
comment. If you add one, measure it first. Earlier sessions guessed and were
wrong about the heading size, the footer badge, the title italics and the table
column widths — all four were caught by Ali's eye, and all four turned out to be
recorded exactly in the source material.

---

## 2. Which mode are you in?

### Cowork (you can reach Ali's machine)

Check by calling any `mcp__remote-devices__*` tool. If they work:

| Path | What it is |
|---|---|
| `~/dev/tex/nulabreport/` | **This package. The single source of truth.** |
| `~/dev/python-projects/pdfmd.py` | Ali's markdown→PDF wrapper. Patched for this pipeline; back it up before touching it. |
| `.../Fall26/CHEM212L/labreports/` | Current course folder (CHEM212L, organic chemistry 2) |
| `.../Summer26/CHEM211L/labreports/` | Last term's reports and the graded PDFs used as reference. **Do not change anything here** — it is finished coursework, and `pdf/` is the measurement ground truth. |

Work on the files in place with `device_bash`. Stage a file into the container
only when you need to *look* at it (a PDF page, an image) or need a tool the
Mac's sandbox VM lacks. Build and measure in the container, then write results
back with `device_commit_files`.

### Chat / project-knowledge only (you cannot see his disk)

You have whatever is in project knowledge plus whatever Ali uploads. Ask him for
a zip of `~/dev/tex/nulabreport/`; that folder is self-contained. To render, you
also need the reference material only if you are re-deriving measurements — the
graded PDFs and the `.dotx` are **not** in the package and must be asked for
separately.

Set the sandbox up with `dependencies/setup-sandbox.sh`, verify with
`dependencies/smoke-test.sh`, then hand changed files back for him to drop in.
Do not assume anything in project knowledge is current — the package on his disk
is authoritative and this is under active development.

---

## 3. The loop for any change

```bash
bash dependencies/setup-sandbox.sh     # first time in a fresh container
# ... edit nulabreport.sty / nulabreport.lua ...
bash dependencies/smoke-test.sh        # must pass before you show Ali anything
```

The smoke test builds `LR_sample.md` with all three engines and checks the
things that have actually broken before: landscape pages are genuinely wide and
not `/Rotate`d, all engines agree on pagination, the compound library resolves,
citations render, and the footer badge measures 0.430 in wide sitting 0.683 in
above the page edge. It exits non-zero on failure.

Then **look at the output**, do not just trust the exit code. Render to PNG and
read the image:

```bash
pdftoppm -r 300 -png out.pdf pg
# then use the Read tool on pg-1.png
```

For a claim about geometry, measure it rather than eyeballing:

```python
from PIL import Image; import numpy as np
a = np.array(Image.open("pg-1.png").convert("RGB"))
# inches = pixels / 300
```

Bump the version in `nulabreport.sty` and add a `CHANGELOG.md` entry in the same
change. `\listfiles` in a test document prints the version actually in use,
which is how you tell a stale install from a real bug.

---

## 4. Where things are, and why

| File | Contains |
|---|---|
| `nulabreport.sty` | Everything visual. Sections are numbered and commented; §2 holds the measured constants. |
| `nulabreport.lua` | Markdown tables → house-style ruled tables. pandoc 3 AST only. |
| `chemicals.tex` | Compound library. Add compounds here, never inline in a report. |
| `nulab.bib` | Shared bibliography, mostly PubChem, keyed to the compounds. |
| `nu-labreport.csl` | Citation style: APA 7 with superscript bracket citations. |
| `metadata.yaml`, `preamble.tex` | Templates copied into each course folder. |
| `install.sh` | Symlinks the folder into `TEXMFHOME` and the CSL into pandoc's data directory. Nothing is ever copied into TeX Live. |
| `dependencies/` | Sandbox setup, smoke test, and the notes for both. |
| `LR_sample.md` | The exercise document. Keep it exercising every feature — it is what the smoke test builds. |

### Design decisions worth not re-litigating

- **eso-pic, not fancyhdr**, for the header and footer. fancyhdr latches
  `\headwidth` on the first page and silently dropped its whole centre slot on a
  resized page. This cost a lot of time to diagnose; do not switch back.
- **Physical page-register swap, not pdflscape**, for landscape. The real Word
  page is genuinely wide with no `/Rotate`; pdflscape turns the logo and footer
  sideways. `\hsize`, `\vsize` and `\columnwidth` must be reset alongside
  `\textwidth` — none of them follow it.
- **Ruled grids, not booktabs.** Every table in the graded corpus is a full Word
  grid. This is deliberate house style, not an oversight.
- **`\usepackage` lives in `preamble.tex`, not `metadata.yaml`.** pandoc's
  `--include-in-header` replaces the `header-includes` variable rather than
  adding to it.
- **Alignment cells are groups.** `\chemical` is expanded at the start of a
  table cell, so its field assignments are global — a local one is undone by the
  first `&`.

---

## 5. Helping Ali develop it

He is a chemistry student, not a LaTeX developer, and he should be able to
explain how his own reports were produced. That shapes how to help:

- **Explain the mechanism, not just the fix.** He catches real problems by eye
  and wants to know why they happened.
- **Keep the markdown boring.** Every piece of raw LaTeX a report needs is a
  failure of the package. When he has to write `\begin{...}` for something
  common, that is a feature request.
- **Show him the render.** He judges visually and is usually right. Send a
  cropped PNG of the part in question rather than describing it.
- **Say when something is unverified.** The sandbox lacks STIX Two, so sandbox
  output is close but not pixel-identical; a change is not proven until it has
  been built on his machine.
- **Do not write his reports.** The package formats; the science, data,
  discussion and error analysis are his. See
  `INSTRUCTIONS_for_future_claude_LR.md` in project knowledge for how report
  *content* work is done, and `WORKFLOW_pandoc_pipeline.md` for what supersedes
  it.

---

## 6. Open threads

- The package has been built and verified in a container, but **had not yet been
  compiled on Ali's Mac** as of v1.1.0. First real run may surface font or path
  issues.
- `dependencies/fonts/` is empty until Ali copies STIX Two Text and Math into it;
  see `dependencies/README.md`.
- CHEM220L (quantitative analysis) has no instructor template — the `qca` option
  is our own design and may need revising once a report comes back graded.
- CHEM341L (biochemistry) issues a different form per report, so nothing is
  hardcoded: `\sample` and `\physical` plus ordinary markdown tables.
- A citation inside a `\chemicals{...}{caption}` caption is not processed.
  Markdown table captions are fine. See the manual's limitations.
