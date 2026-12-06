# To do

Audited against the v2.2 tree on 2026-12-06. For working rules see
[CLAUDE.md](../CLAUDE.md). For release history see [CHANGELOG.md](../CHANGELOG.md).

## Authoring and report behaviour

- **CHEM341L starter.** The `biochem` kit mode and Word profile exist, and a
  Markdown report has been built for Lab 4. Decide what to put in a reusable
  starter because the course issues its own form for each experiment. The
  existing mode takes `studentid` and optionally `term`.
- **Biochemistry PDF and DOCX parity.** The Office tests check the form,
  headings and running head in DOCX XML. Add a smoke fixture that builds both
  formats from the same `biochem` kit report and checks the shared content and
  layout fields (pdfmd D59).
- **Citations in Chemicals captions.** Pandoc's citeproc cannot see a citation
  inside the caption argument of `\chemicals`. Cite in the introductory
  sentence for now. Supporting caption citations would require the caption
  text to reach citeproc before becoming a TeX macro argument.
- **Unknown compound IDs in direct row calls.** The wrapper commands give a
  readable warning row. Direct calls such as `\chemical` can silently produce
  empty cells. Preserve the separation between the ID check and the alignment
  row, as described in [the prelab-mode lesson](LESSONS.md).
- **Tables and nearby blocks at page breaks.** The grid-table probe moves a
  heading with its table. Booktabs still needs a probe that includes its
  caption, header and the first unbreakable set of rows. Grid captions still
  follow the longtable and can land on the next page by themselves. Check
  layout and page-break behaviour before changing where the caption is built.
- **Oversized tables in `multicols`.** Both table styles use a plain
  `tabular` there. One must fit within a single column, and cannot split
  across pages. Keep this as a documented limit until a real report needs
  a wider or longer table.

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
- **Report-local copies of shared files.** pdfmd's format-2 kit
  `kit-resource-hidden` diagnostic covers resource filenames that a local
  file shadows. Check coverage of a hand-loaded preamble and Lua filter
  outside kit mode before deciding whether another warning is needed.
- **irspec dependency resolution (D219, D221, D222).** Packed archives
  already carry `irspec.sty`. The planned pdfmd integration compares the
  bundled, supplied and installed copies by package date/version, preferring
  the installed copy on a tie. Support kit and course pins and fetch from
  GitHub only on explicit update. Cover the Python tools in the same workflow.
- **CRC Handbook source.** The extracted text belongs under
  `package/library/pubchem/crc/`. Restore the local Handbook PDF link only
  when the source is available. Both files stay out of git.

- **Office unit tests fail.** `tests/test_office_lua.py` fails 10 of its 13 tests (authors
  joined with a comma, the biochem form and running head, the unknowns alias, standalone table
  numbering) on this Mac with Pandoc 3.13 and with pdfmd 3.34.538 and 3.34.559 alike. The same
  10 fail on the tags v2.0.1, v2.1.1a and on v2.1.5, so they are not new; the cause is not
  diagnosed. The tests build a DOCX through pdfmd and expect nulabreport's form, so check first
  whether that build finds `package/nulabreport.kit` and the Office profile after the v2 layout
  change. The smoke test does not cover them. Run one module with
  `python3 -m unittest discover -s tests -p 'test_office_lua.py'`; the tests that import irspec
  also need `PYTHONPATH=<irspec>/src`.

## Work owned by irspec

- **UV-Vis coverage.** irspec already checks real `.vspd` conversion, peak
  extraction and `.vqud` quantitation. Add coverage for a transmittance
  spectrum, a multi-spectrum file and quantitation from another instrument
  when suitable fixtures are available. Check a UV-Vis stack or overlay
  with an `xmin` or `xmax` set on one panel as well as the single-axis path.

## Decisions

- **CHEM212L `form` or `titlepage`.** Ask the instructor which to standardise
  on for the course. The Word-style form is the default.
- **CHEM220L layout.** Revisit the `qca` design when graded output is available.

## Coursework kept as historical evidence

Finished cloud-storage reports, including the CHEM212L LR1-2 forks of
`chemicals.tex`, `nulab.bib` and the old `metadata.yaml`, stay as they were.
Use an authorised scratch copy for migration or comparison.
