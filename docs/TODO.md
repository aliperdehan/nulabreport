# To do

The package's open items, in one place. Nothing here is pressing unless it says so.
`CLAUDE.md` §6 keeps the standing notes (what to know before touching an area);
this file is the list of things that still need doing, deciding or checking.
When an item is done, delete it here and put the result in `CHANGELOG.md`.

Last reorganised 2026-10-29.

---

## Ideas and features

- **Chemicals and prelab tables: a role line, fewer empty columns, tidier numbers**
  (added 2026-10-29, from a classmate's hand-typed LaTeX table).
  What the classmate's table does better than ours:
  1. An italic line under each compound name saying what it does in this
     experiment (*pellets; ≈0.12 M aq. (titrant)*). Ours has no such field.
  2. A column that is empty for every compound in the report is not shown
     (their ε, PI and Fb were "–" in 4 of 5 rows).
  3. Numbers are decimal-aligned (siunitx `S` columns, text values like "M" or
     "slightly sol." in braces), and the Compound column is wide enough that
     the data, not the name cell, sets the row height.
  4. Units sit in the header (`MM / g mol⁻¹`), so the caption legend stays short.

  The physicochemical / toxicity-hazards-flammability split the classmate
  describes already exists as `\prelabphysical` and `\prelabhazards` (v1.13.0),
  so this is smaller than a new table style. Decide between an optional `role`
  field on `\chemical`/`\prelabphysicalrow`, or a `[compact]` option on
  `\chemicals`. Before starting: check which columns CHEM212L's template
  requires, and whether per-row citations (their `[2, 3]`) fit the
  one-PubChem-citation convention in `CLAUDE.md` §7. A table typed by hand loses
  the single source of truth in `chemicals.tex`, so build it from the library.

- **A calibration-curve plot kind** (found 2026-09, CHEM341L). `parse_vqud.py`'s
  output is concentration against absorbance with a fitted line and its own
  equation and R², a different shape from the trough/apex traces `\labplot` is
  built for. In the manual's Known Limitations; not implemented.

- **`templates/CHEM341L/`.** The `biochem` option is a real layout since v1.30.0
  and one real nulabreport report exists (Lab 4, a markdown report in
  `~/Downloads/Lab4`); Labs 1 to 3 are still Word `.docx`. A template would take
  the front matter (`studentid`, `term`, `pdfmd-options: {kit: nulabreport:biochem}`)
  and the manual's section list, but CHEM341L issues a different form per report,
  so decide what is worth fixing in it before writing one. Also: the manual PDF was not
  rebuilt for v1.30.0 (the `.tex` has the new `biochem` paragraph).

- **Citations inside a `\chemicals{...}{caption}` caption are not processed**
  (the argument is a macro argument; pandoc's citeproc never sees it). Known
  limitation; a fix would have to move the caption out of the macro argument.

- **A typo'd compound id in a long-form `\chemical` call** (bypassing the
  `\chemicals` wrapper) renders as quietly empty cells instead of the "unknown
  compound" message. The check has to stay out of the table row, see `CLAUDE.md` §9.

- **Work at three levels: a bare `.sty`, plain pandoc, pdfmd** (added 2026-10-31, the author's idea).
  Each level has to work without the ones above it, and the README says what each lacks
  (the plot cache and parts are pdfmd-only). Today the package runs on pandoc's stock
  `default.latex`, `preamble.tex` as a `-H` file; there is no custom template, and none is
  wanted (it would have to track pandoc's own). Plan:
  1. Spike first: does `nulabreport.lua` adding `\renewcommand{\LabExperiment}{...}` (from
     `experiment:`, `performed:`, `unknowns:`, `group:` ...) to `header-includes` survive?
     The comment near line 154 of the filter says the `-H` files pdfmd passes replace them;
     bare pandoc may differ. They must land after `\usepackage{nulabreport}`.
  2. A pandoc defaults file `nulabreport.yaml` (`pandoc -d nulabreport report.md`: the
     filter, `nu-labreport.csl`, the preamble, the metadata file).
  3. pdfmd keeps `nulabreport-pdfmd.yaml` (its `latex-keys:`) for versions of the filter
     without the mapping; both emitting the lines only duplicates them.
  4. Smoke test: a bare-pandoc lane and a bare-`.sty` lane, so the claim stays true.
  Recorded on pdfmd's side as entry 3dw (also 3dk, 3du: a kit may name the defaults file).

## Tooling

- **Warn about report-local copies of shared files.** A report folder that holds
  its own `chemicals.tex`, `nulab.bib` or `nulabreport.lua` instead of the
  package's silently ignores later corrections to the master. It cost real time
  twice (`CLAUDE.md` §6 and §7). A `diff`-and-warn step in the smoke test or in
  `pdfmd` would close it; or make the three links by `install.sh`.

## Decisions waiting on someone

- **Which layout to standardise on: `form` (Word convention, the default) or
  `titlepage`.** Ask the CHEM212L instructor, then use one per course; mixing
  them inside a course looks careless.
- **CHEM220L's `qca` option is our own design.** Revise it once a graded report
  comes back.

## To verify, may already be done

- **Tables inside `multicols` (v1.29.1): limits not handled.** A table is a plain
  `tabular` there, so it cannot break across pages and must fit one column; a table
  wider than its column protrudes (no shrink-to-fit). Nothing needs it yet (LR6's
  three tables each fit a column). If one does: split the table by hand, or scale a
  too-wide one with `\resizebox` (`graphicx` is loaded), which also shrinks its font.

- **The `xcolor` clash with a newer pandoc.** `nulabreport.sty:197` still says
  `\RequirePackage[table]{xcolor}`. Pandoc's template loads `xcolor` without
  options first, which raised "Option clash" with pandoc 3.11. The Mac now has
  pandoc 3.12 and builds work, so this may no longer happen, or something
  else is masking it. Check with a bare build of a report under `pdfmd
  --no-cache`; if it clashes, `\PassOptionsToPackage{table}{xcolor}` has to come
  before pandoc's template loads it (i.e. from `header-includes`).
- **The 2026-09-28 manual review.** Of its three findings, the absolute
  `~/dev/python-projects/pdfmd.py` path is no longer in the manual, the
  `\procstep` keys table row was rewritten, and manual line 198 now names the
  three files to delete before sharing. Look at the rendered page for the
  `\procstep` keys table to confirm no cell still runs off the edge. Minor and
  open: §4.6 explains `\irspectrum`'s second optional argument (`placement`,
  default `[H]`) only later, under `\irspectrumstack`.

## Declined (do not do unless the author raises it)

- **`LR1-2/tex/chemicals.tex` and `tex/nulab.bib` are forked copies** of the
  master, missing about 230 and 1000 lines. Report folders in cloud storage are
  off limits (author's instruction, 2026-09-28); only files under `~/Downloads`
  may be touched. The same goes for `LR1-2/metadata.yaml`, an old copy without
  the `parts: auto` line.
