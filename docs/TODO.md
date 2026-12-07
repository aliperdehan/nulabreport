# To do

Audited against the v2.2 tree on 2026-12-06. For working rules see
[CLAUDE.md](../CLAUDE.md). For release history see [CHANGELOG.md](../CHANGELOG.md).

## Authoring and report behaviour

- **Tables and nearby blocks at page breaks.** The grid-table probe moves a
  heading with its table. Booktabs still needs a probe that includes its
  caption, header and the first unbreakable set of rows. Grid captions still
  follow the longtable and can land on the next page by themselves. Check
  layout and page-break behaviour before changing where the caption is built.
- **Tables beyond the `multicols` limits.** A table needing less than
  80% of its original size to fit, or a single row group taller than a
  column, still needs editing or a full-width placement.

## Build routes and dependencies

- **Three independent routes (pdfmd 3dw, 3dk, 3du).** Direct LaTeX and
  the pdfmd kit already build. Plain pandoc still needs a defaults file and
  a way for the Lua filter to map cover metadata. First check whether pandoc
  retains filter-generated `header-includes` when `-H` supplies the
  preamble. The generated commands must follow the package load. Keep
  pandoc's stock template and avoid emitting the same commands from both
  kit and filter. Add a plain-pandoc smoke lane beside the direct LaTeX
  and kit checks. Test the order of the `xcolor` loads here too: the pinned
  pdfmd LuaLaTeX fixture builds, and the package still requests `[table]`
  outside slides, which can clash with a template that loads it first.
- **Report-local copies of shared files (D244).** Decided: pdfmd emits one mutable diagnostic when a
  report-local `nulabreport.sty`, `irspec.sty` or Lua filter shadows the installed copy, naming both paths
  and versions where known. Built in pdfmd (run dr54); nothing to do here until it lands.
- **irspec dependency resolution (D219, D221, D244).** Packed archives already carry `irspec.sty`. Decided:
  `irspec: VERSION` in the kit root pins the version for every mode, and the same key inside a mode
  (`modes: genchem: irspec: VERSION`) overrides it for that mode. The newest copy among bundled, given
  path and `kpsewhich` wins, the installed copy wins a tie, and GitHub is asked only on an explicit
  update. pdfmd side first (run dr54), then the kit and manual here (run n208).
## Decisions

- **CHEM220L layout.** Revisit the `qca` design when graded output is available.

## Coursework kept as historical evidence

Finished cloud-storage reports, including the CHEM212L LR1-2 forks of
`chemicals.tex`, `nulab.bib` and the old `metadata.yaml`, stay as they were.
Use an authorised scratch copy for migration or comparison.
