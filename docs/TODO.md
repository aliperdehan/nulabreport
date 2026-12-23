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

- **Footer rule and page badge as one drawing.** They are drawn separately, so a
  small picture of the page can show the rule about a pixel above the badge. Draw
  both as one path. The look must not change: compare the rendered pages at
  several resolutions before and after. Low priority, fragile code.
- **Roles beside the names on the title page.** The cover prints "Student:" with
  the authors and "Instructor in charge:". Wanted: one name per line, each with
  its role in small type in brackets. Open: how a role is written in the front
  matter, and whether lab mates are a list of their own.
- **Physics cover in Word.** The Word cover of `look: latex` has a fixed space
  above the title, so it does not rebalance when the block grows the way the PDF
  does. Possible fix: work out the space from the block's number of lines.
- **The manual runs into the margin** in 13 places by more than 10 pt, most of
  them long inline code or wide tables (measured 2026-12-24). Let inline code
  break at braces, commas and `=`, or rephrase.
- **Biochemistry report in Word, by hand.** Compare a `.docx` with its PDF in Word:
  the form, the headings, the tab stop and rule. The running head is not drawn.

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

- **SMILES cache.** When pdfmd can cache drawings made with chemfig, add
  `smiles: true` to the `cache:` line of the three metadata files (approved).

- **Without the lab rules (wanted, not now).** `\usepackage[nolab]{nulabreport}`,
  or simply no lab option, loads the building blocks and does not force the house
  layout. Plots alone already work with `irspec.sty`.

## Ideas, not agreed

- Wording for universities that do not write in English, which also bears on
  Chinese, Japanese and Korean names in the form.

## Decisions

- **CHEM220L layout.** Revisit the `qca` design when graded output is available.

## Coursework kept as historical evidence

Finished cloud-storage reports, including the CHEM212L LR1-2 forks of
`chemicals.tex`, `nulab.bib` and the old `metadata.yaml`, stay as they were.
Use an authorised scratch copy for migration or comparison.
