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
  column, still needs editing or `{.wide}` (full width, since v2.3.15).
- **Two authors on the biochemistry form.** `\author{A \and B}` with
  `[biochem,form]` stops LaTeX with "Extra }, or forgotten \endgroup": the
  "Name:" box prints `\@author` as it is, and `\and` ends a table that is not
  there. The chemistry and prelab forms print "A, B" (tried 2026-12-23).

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

## Owned elsewhere or by the author

- **Manual rewrite from the coverage table.** 331 items, 31 undocumented, 104 without
  an example (the manual audit; the author's item).
- **irspec owns:** the CTAN bundle, Lua readers and auto peaks in TeX, the GUI design, and
  UV-Vis coverage (no instrument data exists for a transmittance spectrum, a
  multi-spectrum file or another instrument's quantitation, so those cases stay
  untested and no synthetic data should be invented).

## Decisions

- **CHEM220L layout.** Revisit the `qca` design when graded output is available.

## Coursework kept as historical evidence

Finished cloud-storage reports, including the CHEM212L LR1-2 forks of
`chemicals.tex`, `nulab.bib` and the old `metadata.yaml`, stay as they were.
Use an authorised scratch copy for migration or comparison.
