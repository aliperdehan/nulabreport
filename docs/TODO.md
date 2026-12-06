# To do

Audited against the v2.2 tree on 2026-12-06. For working rules see
[CLAUDE.md](../CLAUDE.md). For release history see [CHANGELOG.md](../CHANGELOG.md).

## Authoring and report behaviour

- **CHEM341L starter.** The `biochem` kit mode and Word profile exist, and a
  Markdown report has been built for Lab 4. Decide what to put in a reusable
  starter because the course issues its own form for each experiment. The
  existing mode takes `studentid` and optionally `term`.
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
- **Report-local copies of shared files.** In pdfmd 3.34.538, a report with a
  hand-loaded preamble can use local `nulabreport.sty`, `irspec.sty` and
  `nulabreport.lua` without a shadowing diagnostic. The LaTeX recorder
  identifies the styles, and `pdfmd --verbose` identifies the Lua filter.
  Decide in pdfmd whether to extend the kit's `kit-resource-hidden` diagnostic
  to these resolved inputs so it can name both the local and installed paths.
- **irspec dependency resolution (D219, D221, D222).** Packed archives
  already carry `irspec.sty`. The planned pdfmd integration compares the
  bundled, supplied and installed copies by package date/version, preferring
  the installed copy on a tie. Support kit and course pins and fetch from
  GitHub only on explicit update. Cover the Python tools in the same workflow.
- **CRC Handbook source.** The extracted text belongs under
  `package/library/pubchem/crc/`. Restore the local Handbook PDF link only
  when the source is available. Both files stay out of git.

## Decisions

- **CHEM212L `form` or `titlepage`.** Ask the instructor which to standardise
  on for the course. The Word-style form is the default.
- **CHEM220L layout.** Revisit the `qca` design when graded output is available.

## Coursework kept as historical evidence

Finished cloud-storage reports, including the CHEM212L LR1-2 forks of
`chemicals.tex`, `nulab.bib` and the old `metadata.yaml`, stay as they were.
Use an authorised scratch copy for migration or comparison.
