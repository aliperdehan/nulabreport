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

- **Split the tools out: one spectroscopy package with a GUI, and nulabreport v2 depending on it**
  (the author's plan, 2026-11-05; nothing started). Today the spectrum tools and the plot kinds that draw their
  CSVs are spread over three places: `tools/` here (`gc_tool.py`, `parse_vqud.py`, `vspd_tool.py`, ...), the public
  `irspec` repo (IR only; it ships `irspec-ir.sty`, an *excerpt* of `nulabreport.sty` regenerated after every version
  bump), and the kinds themselves in `nulabreport.sty` §15. The plan:
  1. Merge the GC tools and the UV-Vis ones (`.vqud/.vqum/.vqut`, `.vspd`) into the irspec repo (it will need a new,
     wider name), add a GUI so classmates and anyone else can use them, and make it **independent of nulabreport**
     (no NU house style in it).
  2. **Reverse the dependency.** nulabreport stops being the source of the plot kinds and the excerpt; the new
     package owns them (`ir`, `gc`, `uvvis`, `titration`, `ms`, `nmr`, `\labdefineplotkind`) and nulabreport
     imports them, so nulabreport can also work for things that are not NU lab reports.
  3. It breaks existing documents (macro names, where the kinds live, the `tools/` forwarders that
     `spectrum_digitize.py`, the smoke test and the examples use), so it is **nulabreport v2.0.0** by the semver
     rule at the top of `CHANGELOG.md`; a v1.x line stays for the reports already written.
  Before starting: decide the new package's name and licence (irspec is public, nulabreport private); how
  `\labplot` is loaded when only the plotting part is wanted (a standalone `.sty`, as `irspec-ir.sty` already is);
  who owns the smoke test's plot checks; and the migration of the old IR stubs (they cannot be deleted before this:
  plain `python3` does not import irspec, so the `_superseded` copies are what runs). The `.vspd`/`.vqud` readers
  were each reverse-engineered from one or two files; collect more files first (a `%T` spectrum, a multi-spectrum
  `.vspd`, a quantitation file from another instrument), and a fixture for the smoke test (no OLE writer is
  available here, so a real small file would have to be committed).

- **UV-Vis follow-ups (v1.31.0).** `vspd_tool.py` has no smoke-test coverage (needs a real `.vspd` fixture), only
  Absorbance has been seen, and `\labstack`/overlay with `kind=uvvis` was not exercised, only `\labplot`.
  The built-in `uvvis` drops data outside `xmin`/`xmax` (see the comment in `nulabreport.sty`); a stack panel that
  sets `xmin` in its own options goes through the same style, unchecked.

- **`\flushbottom` opens a gap between a heading and an `[H]` plot** (seen 2026-11-05 while building
  `examples/tex/plot-kind-demo.tex`). A page whose next block (the next subsection heading plus its plot) does not fit
  is stretched to the bottom: the first heading stayed at the top, its 9.5 cm plot moved down by about 6 cm, a large
  white gap between them. The demo now uses `\raggedbottom` (a comment there says why); a real report that runs
  into it has no such switch, and §7 of `CLAUDE.md` only describes the cascade, not this. Reproduce with the
  demo minus that line (the PDF before this change is in `backups/`), then decide: a `\vfil`-free fix in the
  `[H]` placement code, or a note in the manual.

- **A calibration-curve plot kind** (found 2026-09, CHEM341L). `parse_vqud.py`'s
  output is concentration against absorbance with a fitted line and its own
  equation and R², a different shape from the trough/apex traces `\labplot` is
  built for. In the manual's Known Limitations; not implemented.

- **`templates/CHEM341L/`.** The `biochem` option is a real layout since v1.30.0
  and one real nulabreport report exists (Lab 4, a markdown report in
  `~/Downloads/Lab4`); Labs 1 to 3 are still Word `.docx`. A template would take
  the front matter (`studentid`, `term`, `pdfmd-options: {kit: nulabreport:biochem}`)
  and the manual's section list, but CHEM341L issues a different form per report,
  so decide what is worth fixing in it before writing one.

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

- **The style-regression test writes its output onto TeX's search path; found 2026-11-13.**
  `dependencies/test_style_regressions.py` (and `smoke-test.sh`) write each case to
  `backups/style-regressions/<case>/`, copies of `nulabreport.sty` and `test.aux` among them. The checkout
  is on kpathsea's path (`~/Library/texmf/tex/latex/nulabreport` links to it, searched recursively, ignored
  folders too): `kpsewhich -all nulabreport.sty` lists ten copies and `kpsewhich test.aux` finds one in
  the backups. The real style is still found first, but any file name that only the copies have lands in
  test output (the hazard of the stray `input.aux` of 2026-11-12). Write the cases to `$TMPDIR` (or
  outside the TeX tree), then move the folder to the Trash. (pdfmd notes: 3fn.)
- **The plot-cache check fails since v1.31.23 (N2.3, inherited fonts); found 2026-11-13.** Three of its
  checks fail: the second `--cache-plots` build stores plots again, and its pages differ from the uncached
  build (86 of 1241 words, picture difference 135/255). The difference is all on the two pages holding
  the four identical plots inside `\sffamily`/`\bfseries`/`\itshape` groups that N2.3 added to the check
  (`dependencies/plot_cache_check.py`, the `975-hidden-state.md` part). The cold cached build matches the
  reference exactly; the warm one draws those plots at another size. So the font context in the key is
  probably not the same from one build to the next. It reproduces alone on v1.31.37 (a worktree at
  `1f835d1`, 1710 s) as well as on v1.31.38, so it is not the gel work. No full pass has been recorded
  since 2026-11-10. Then the full run of v1.31.39 (2026-11-13, parallel, 1213 s) passed all of it
  (largest picture difference 43/255): intermittent, not fixed, so this stays open.
- **Headings and captions that a table leaves behind** (found 2026-11-13/14, v1.31.39-v1.32.0). Two cases,
  both longtable's own behaviour, not fixed:
  1. A booktabs table that does not fit under a heading (a kept-whole table, or one whose caption, header
     and first row do not fit) starts on the next page and the heading stays at the bottom of this one.
     v1.32.0 fixed it for grid tables only (`\LabTableNeed`, written by the filter before the headings);
     the booktabs probe would also have to measure the caption row.
  2. A grid table's caption comes after `\end{longtable}`, which ends with a `\penalty\z@`: when the table
     just fits, the caption alone goes to the next page (forced with a 6-row table at 0.76-0.78 of the
     page). Tying it means a caption inside the table (a last row) or patching `\endlongtable`; both change
     every grid table's look or longtable internals, so decide first.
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
