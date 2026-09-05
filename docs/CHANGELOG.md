# Changelog — nulabreport

Machine-readable companion to the changelog section of `nulabreport-manual.pdf`.
Newest first. Versions follow semver: a **major** bump changes how a report is
written, a **minor** bump adds something, a **patch** bump fixes appearance
without changing what you type.

The version string lives in one place, `nulabreport.sty`:

```latex
\ProvidesPackage{nulabreport}[2026/09/02 v1.4.0 NU chemistry lab-report house style]
```

Bump it there and add an entry here in the same commit. `\listfiles` in a test
document prints the version actually being used, which is the quickest way to
check an install is not stale.

---

## v1.4.0 — 2026-09-05

### Added

- **A second front-matter layout.** `\usepackage[titlepage]{nulabreport}` opens
  with a separate title page — university, school, logo, course, report number,
  title, students, instructors and both dates — instead of the Word form's
  inline title block. Header and footer are suppressed on that page. Everything
  from page two onward is identical between the two. `form` stays the default.
  Proportions taken from a submitted CHEM212L report.
- Optional title-page fields, all of which vanish when unset: `course`,
  `section`, `instructor` (comma separated, one name per line), `performed`.
  pdfmd translates them from the front matter alongside `experiment`/`group`.
  `\role{...}` sets a parenthetical after a name.
- `\labsetup{secnumbers=roman|arabic|none}`. Roman stays the default; Arabic is
  just as common among students.
- The 28 unit shortcuts from the NU CHEM101L class — `\gmol`, `\kjmol`,
  `\moldm`, `\jgk` and the rest. Each expands to exactly the siunitx spelling
  it replaces, so output is unchanged and only typing is saved.

### Changed

- **The manual is now written for a general reader.** Personal paths, course
  folders, open decisions and the guidance for AI sessions have moved out of it
  into `LOCAL-NOTES.md`, which together with `CLAUDE.md` can simply be deleted
  before sharing the folder. Nothing else in the package refers to either.
- The smoke test additionally builds both layouts and both numbering styles.

### Fixed

- `\LabIfSet` no longer uses `\edef`: `\@title` may contain `\\` and
  `\@author` may contain `\and`, both of which expand recursively and exhaust
  the input stack. It uses expl3's blank test, which expands its argument once.
- `\NewDocumentCommand` arguments are short unless declared `+m`; the branches
  here contain `\par`.

---

## v1.3.0 — 2026-09-05

### Changed

- **Colour is now chosen as a scheme, not one setting at a time.** The
  department accepts three logo variants and each pairs with its own footer
  badge; the measured maroon belongs with the brown Word logo and clashes with
  the gold one. `\labsetup{scheme=...}` sets logo, badge and link colour
  together:

  | scheme | logo | badge |
  |---|---|---|
  | `black` (default) | black vector | black, white number |
  | `gold` | official gold/olive vector | olive `#58574B`, white number |
  | `word` | the .dotx's brown raster | maroon `#943734`, white number |

- Default is now `black`: it is the variant the other NU LaTeX template also
  defaults to, it prints cleanly, and it avoids pairing a gold logo with a
  maroon badge.
- Hyperlink colours follow the scheme instead of always being maroon.

### Added

- `\labsetup{footerbg=...}` and `\labsetup{footertext=...}`. `footerbg` takes
  either a hex triplet (`E0B154`) or a defined colour name (`nugold`,
  `nuolive`, `numaroon`).
- `nu-logo-black.pdf` and `nu-logo-gold.pdf`, both vector and trimmed to their
  ink. `nu-logo.png` stays, being what eight graded reports were submitted with.
  The brown-vector and maroon-vector experiments from v1.2.0 are dropped — they
  are not variants anyone uses.

### Fixed

- A stray `\makeatother` inside the package switched `@` off for every
  `\define@key` after it. A `.sty` is already read with `@` as a letter, so the
  pair should never have been there.
- The smoke test found the page badge by its colour, which broke the moment the
  default scheme stopped being maroon. It now finds it by shape — the badge is
  the only solid filled block in the footer band — and additionally checks that
  the logo lands on the reference footprint whichever variant is selected.
  Verified: all three schemes render the logo at x 1.0000-2.6400 in,
  y 0.4900-0.8633 in, identical to the original raster.

---

## v1.2.0 — 2026-09-05

Harvested from two outside sources: a public NU lab-report LaTeX template
(`github.com/.../lab-report-template`, a CHEM101L class by another NU student)
and a well-formatted CHEM212L report by Ansar Seitkali.

### Changed

- **The logo is now vector.** `nu-logo.pdf` replaces `nu-logo.png`. The raster
  was a scrape — the .dotx's own alt-text points at an image-host URL — and its
  colours had drifted from the official `#E0B154` gold and `#58574B` olive to
  `#795642` and `#4B483F`, darkened by recompression, the shield severely. The
  vector is trimmed to its ink bounding box, so `height=\LabLogoH` reproduces
  the raster's printed footprint exactly: measured x 1.0000–2.6400 in,
  y 0.4900–0.8633 in against the reference 1.0000–2.6400 / 0.4900–0.8633.
- `assets/nu_logo.png` beside a report no longer overrides the logo
  automatically; use `\labsetup{logo=...}` to choose one deliberately.

### Added

- `\labsetup{logo=...}` — `nu-logo-legacy` keeps the old brown shield in
  vector form, `nu-logo.png` falls back to the raster.
- `nu-logo-legacy.pdf`, the same vector with the shield recoloured to the
  raster's `#795642`, for visual continuity with reports already submitted.
- Units siunitx lacks: `\molar`, `\atm`, `\torr`.
- `\xoverline{x}` — an overline scaled to the symbol, for sample means.

### Confirmed, not changed

- The footer strapline is a shared NU convention, not something specific to one
  course: the CHEM101L class independently uses
  `Department of Chemistry, School of Sciences and Humanities | <course>` with
  the same `|` separator and the same two-cell band. Its author defaulted the
  badge to black with white text, having no measurement for the maroon; ours
  keeps the measured `#943734`.

---

## v1.1.0 — 2026-09-02

### Changed — appearance

- **Maths face paired with the body text.** pandoc's template loads
  `unicode-math` for lualatex and xelatex and leaves equations in Latin Modern
  Math unless a `mathfont:` is given, which puts Computer Modern letterforms in
  the middle of STIX Two Text prose. The package now sets STIX Two Math — the
  companion face of the same family — at `\AtEndPreamble`.

### Added

- `\labsetup{mathfont=...}`, with `none` to leave maths untouched.

### Notes

- Guarded twice: `\setmathfont` does not exist under pdflatex, and
  `\IfFontExistsTF` keeps a missing font from being fatal. Verified: a bogus
  font name still produces a PDF, with a warning in the log.

---

## v1.0.0 — 2026-09-02

First packaged release. Everything below previously lived in a loose
`preamble.tex` copied from folder to folder.

### Added

- Packaged as `nulabreport` with course options `orgchem`, `genchem`, `qca`,
  `biochem`. A course folder now needs only a two-line `preamble.tex` and a
  copy of `metadata.yaml`.
- `nulabreport.lua`: ordinary markdown tables render in house style — fully
  ruled grid, bold repeating header, centred italic caption — with citations
  working inside the caption.
- Compound library: `\DeclareChemical` once in `chemicals.tex`, then
  `\chemicals{acetanilide, water}{caption}` in a report. Fields `name`, `mm`,
  `mp`, `bp`, `mpbp` (merged cell for decomposers), `density`, `solubility`,
  `flammability`, `hazards`, `source`.
- `nulab.bib`: one shared bibliography across every report and course, with a
  `pubchem-*` key per compound so data and provenance stay together.
- `labtable`, `labtabular`, `sidetable`, `sidefigure`, `sidebyside`.
- `\sample` and `\physical` for courses whose form is issued per report.
- `\labsetup{...}` for the handful of settings meant to be overridden:
  `kicker`, `separator`, `pagenumcolour`, `logoheight`, `badgewidth`,
  `footerbottom`, `chembleed`.
- Title block driven by pandoc metadata (`title`, `author`, `date`) plus
  `experiment` and `group`, which pdfmd translates.
- This manual, with a provenance table listing every measurement and its source.

### Changed — appearance

- **Headings** corrected to 12 pt, the same size as body text, from the Word
  `LRH1`/`LRH2`/`LRH3` styles. Second-level headings are block-level with an
  automatic colon, not run-in.
- **Title block** rebuilt from the Word table's six-column grid: value columns
  align across rows (the name's first letter sits above the experiment digit),
  the date value is flush on the right margin, and the experiment title is
  roman rather than italic.
- **Footer** rebuilt from measurements: two-line right-justified strapline, a
  badge whose height follows the line count (0.300 in at one line, 0.493 in at
  two), the whole block anchored 0.6833 in above the page edge and growing
  upward. Page number white.
- **All tables ruled**, matching the corpus — LR1's results table is a full
  Word grid just as its chemicals table is.
- **Chemicals column widths** rebalanced away from the numeric columns towards
  Toxicity/Hazards (0.216 → 0.328 of the block), so a typical row is two lines
  rather than four.
- **Markdown pipe tables** are sized to their contents and centred rather than
  stretched across the text block; grid tables keep their proportions.
- **Equation and reaction numbers** set bold; `chemfig` angle increment set to
  30°, so `[3]` is straight up.
- **Captions** centred, italic, 10 pt, below the float — style `LRCaption`.
- **QCA strapline** sits on its own footer line with no separator instead of
  being split mid-phrase.

### Fixed

- Header and footer drawn with `eso-pic` instead of `fancyhdr`, which latched
  its `\headwidth` on the first page, dropped its footer entirely on a
  landscape page, and left the page after one with a stranded footer.
- True landscape pages by swapping the physical page registers, replacing
  `pdflscape`, whose rotation turned the logo and footer sideways. `\hsize`,
  `\vsize` and `\columnwidth` are reset alongside `\textwidth`, without which a
  figure on the wide page silently kept the portrait width.
- References moved to pandoc's citation processor with an APA-7
  superscript-bracket style, reading BibTeX or inline YAML. The spurious blank
  line pandoc leaves between reference entries is removed.
- `\chemical` makes its field assignments globally: it is expanded at the start
  of an alignment cell, and a local assignment is undone by the first `&`.
- Rows are collected into a token list before the table is opened; running the
  list mapper inside the alignment left an extra empty row.

### pdfmd changes made alongside this release

Backed up as `pdfmd.py.bak-20260902`.

- A document's own `header-includes` is extracted and re-appended after the
  preambles. pandoc's `--include-in-header` *replaces* a metadata
  `header-includes` rather than adding to it, so any per-report preamble
  addition was previously discarded whenever a `preamble.tex` existed.
- Front-matter keys `experiment:` and `group:` become `\renewcommand` lines for
  the LaTeX side.
- Lua filters are auto-discovered beside the document or its metadata, but only
  under two names — `<document>.lua` and `nulabreport.lua` — so an unrelated
  `.lua` file can never silently change a render. They are passed after
  `--citeproc` so citations are resolved before the filter reads them.

---

## Known limitations

- A citation written inside a `\chemicals{...}{caption}` caption is not
  processed: the caption is a LaTeX macro argument, which pandoc's citation
  processor never sees. Cite the source in the sentence introducing the table.
  Markdown table captions do not have this restriction.
- Row spans in markdown tables are passed through as ordinary cells. Use
  `labtable` with `\multirow` when you need them.
- `sidetable` is `wrapfig` underneath, so it will not sit correctly if started
  in the last few lines of a page.
