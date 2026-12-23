# Working on nulabreport

nulabreport is a chemistry student's lab-report package. The student writes
a plain Markdown `report.md`, and pdfmd builds a PDF in the Nazarbayev
University Department of Chemistry house style. The LaTeX style supplies
the layout and the Pandoc Lua filter translates constructs such as tables.
irspec processes instrument data and images and draws the figures.

Read [the manual](docs/nulabreport-manual.tex) (build the PDF with `bash docs/build-manual.sh`) before editing. It explains
the public commands and records where the layout measurements came from.
Check the top of [CHANGELOG.md](CHANGELOG.md) for changes since the manual's
version. [Converting an old report](docs/migrating-from-v1.md) is the migration recipe and
[TODO.md](docs/TODO.md) tracks open work.

## Work on the rule

- Fix the package rule that produced a problem. Use an authorised copy of
  an affected report to reproduce it. Finished coursework and cloud-storage
  report folders are reference material, including legacy local library
  copies. The author supplies the science, data, discussion and error analysis.
- Measure geometry from the departmental template XML or an authorised
  reference PDF. For a PDF measurement use a 300 dpi Poppler render and
  divide pixel distances by 300 for inches, or read point coordinates from
  the PDF. Record the source beside any new or changed layout constant.
- Keep common report constructs easy to write in Markdown. Explain the
  cause of a fix and show the relevant rendered page or crop. Ask the
  author to decide visual conventions, course layout, new public syntax
  and changes to established defaults. Read the open decisions before
  proposing one again.
- Establish a clean pre-edit Git state and reproduce the problem in this
  checkout before editing. Follow the current run's scope, checkout and
  permission instructions. Preserve pending edits. Keep temporary copies and backups outside the
  checkout. Back up an untracked report PDF in temporary storage before an
  authorised overwrite.

## Repository map

| Path | Purpose |
|---|---|
| `package/nulabreport.sty` | House geometry, fonts, covers, headers and footers, tables, chemistry and integration with irspec. The numbered source sections start with the measured constants. |
| `package/nulabreport.kit` | pdfmd format-2 template kit. Its modes are `genchem`, `qca`, `orgchem`, `biochem`, `prelab`, `phys` and `pres`. Course aliases, mode defaults and preamble additions live here. |
| `package/metadata/` | Shared defaults, mode defaults, `nulabreport.lua` (Pandoc 3 AST), chemistry CSL with superscript brackets, and IEEE CSL for prelab and physics. |
| `package/library/` | `chemicals.tex` and `nulab.bib` are shared. `pubchem/` has record, CRC and SDS tooling. Read its guide before changing a compound. |
| `package/assets/` and `package/office/` | Logos, Office profiles, reference templates and their assets. |
| `templates/` | Course skeletons, `new-report.sh`, the legacy shared `preamble.tex` and snippets with a build check. Template report PDFs are made on demand. |
| `examples/` | Examples, their published PDFs, and the build script. Sources are under `examples/tex/`. |
| `tests/` and `vendor/` | Test harness, fixtures and checks, plus bundled STIX Two Text/Math and chemfig for a suitable sandbox. |
| `scripts/` and `docs/` | Installation, archives, updates and generators, and the manual source, figures and working notes. |

Only `package/` belongs on the TeX path. pdfmd is a separate executable on
`PATH`. Use the selected or pinned launcher and record `pdfmd --version`.
The irspec executable and its source style, `tex/irspec.sty`, belong to
the irspec project. The house style asks for `irspec.sty` dated 2026/12/04 or later
(`\RequirePackage{irspec}[2026/12/04]`). irspec 0.6.x
renamed some private macros the tests probe. Select the irspec copy
specified for the run.

For a normal installation, `bash scripts/install.sh` links `package/` under
`TEXMFHOME/tex/latex/nulabreport` and both CSLs into Pandoc's data directory.
The Windows twin `scripts\install.cmd` runs in Command Prompt and preserves
CRLF. It tries `mklink /D`, a directory junction, then a marked copy, and
reports when a copy needs refreshing. Both accept `--uninstall`.
`irspec tex link` exposes the style and `irspec tex link --status`
reports the active copy. Follow the run's permissions for live links.

Use `python3 scripts/pack.py --list` to see the groups. The archive takes
`irspec.sty` from `kpsewhich` or `--irspec FILE`, puts it at
`package/irspec/irspec.sty` and records its version in `PACKED.txt`.
`--no-irspec` omits it. Internal links are materialised by default and can
be preserved with `--keep-symlinks`. Omit local notes and private material
when sharing.

Decisions D219, D221 and D222 specify future pdfmd dependency resolution
for the style and Python tools. Compare bundled, supplied, installed and
explicitly fetched copies by the style's package date/version, with the
installed copy winning a tie. Allow pins in the kit and course settings.
GitHub access is for an explicit update. The packer and irspec's own TeX
link command exist today. The kit resolver is planned.

## Build a report

For a chemistry course set `options: {kit: nulabreport:orgchem}` in the
course's `.pdfmd/config.yaml` (use `qca` for CHEM220L). Put shared author,
course and instructor fields in `.pdfmd/metadata.yaml` and report-specific
fields in `report.md`. pdfmd searches the folder layers from the report
upwards. Folder kit selections are by name. Use
`pdfmd --kits nulabreport` to inspect the kit on the current TeX path.
The kit supplies the preamble, Lua filter and paths to `library`, `metadata`
and `assets`. pdfmd uses its `latex-keys` and `picture-cache` blocks
when it detects a direct package load too. Change a course mode or metadata
file in the kit when its mapping changes.

```bash
bash templates/new-report.sh CHEM212L dummy "$scratch/organic"
bash templates/new-report.sh CHEM220L empty "$scratch/quantitative"
bash templates/new-report.sh PHYS161 "$scratch/physics"
(cd "$scratch/organic" && pdfmd --no-cache report.md)
```

`dummy` includes placeholder prose and sample constructs, and `empty` keeps
the headings. Both chemistry scaffolds have `report.md` and `parts/`.
The chemistry starter creates local course settings if it finds no ancestor
config through the Git root or filesystem root. PHYS161 takes no variant.
CHEM101L's Markdown template keeps its legacy links. Rebuild v1 reports
using `v1-final` in a separate checkout and migrate only copies.
[Migration recipe](docs/migrating-from-v1.md).

For a PDF build use pdfmd, including when diagnosing a regression. It
injects cover fields, discovers build inputs, enables citeproc and may
try another font or engine. Check the engine that succeeded. Pin it with
`pdfmd -e lualatex report.md`. Use `pdfmd --stop-at tex report.md -o report.tex`
in scratch to inspect the generated TeX. Use bare Pandoc for focused AST
or writer probes. Direct LaTeX sets cover fields with `\renewcommand`.

Reports in parts keep report-relative paths even inside `parts/NN-name.md`.
`pdfmd 'report#discussion'` builds one part. The filter sees `pdfmd-partial`
and should tolerate an absent section or appendix. The independent
`-r/--report` route has different discovery behaviour. Fence multi-argument
raw TeX in a `{=latex}` block or use a fenced `\input{tex/fragment.tex}`.
Pandoc can rewrite bare TeX after the first brace group or insert paragraph
breaks into schemes. If a manual caption starts with `\LabCaptionBegin` in
Markdown prose, put the text on the same line. Use single-quoted YAML
scalars for strings containing TeX backslashes, such as `date: '\today'`.

Use the kit library, filter and bibliography. In a direct preamble use
`\input{chemicals}`. A report-local `chemicals.tex`, `nulab.bib` or
`nulabreport.lua` can take precedence and look like a failed package fix.
Check the actual inputs and diff any local copy against the shared file.
Keep `\usepackage` in the preamble for direct loading. Pandoc's `-H` and
metadata `header-includes` need an order test if changing how either
injects TeX. In the pdfmd kit, bracketed Markdown citations work in fenced
`\chemicals`, `\prelabphysical` and `\prelabhazards` captions.
The established PubChem convention is one combined source per
report, with per-compound entries retained as library provenance.

## Scratch builds and checks

kpathsea searches the TeX tree recursively. A stray `.aux`, `.sty` or
`.tex` under an exposed checkout can silently shadow the intended input
for any LaTeX build. A whole-checkout TeX link also exposes tests and
examples. Keep build work, fonts' caches, temporary copies and logs in
scratch. Use path variables without a trailing slash or `//`. In
kpathsea a double slash requests a recursive search and can make a lookup
scan much more than intended.

Start from the checkout with `IRSPEC_TEX` set to the approved directory
containing `irspec.sty`. Use the run's authorised temporary directory.

```bash
checkout="$(pwd -P)"
temp_parent="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
scratch="$(mktemp -d "$temp_parent/nulabreport-check.XXXXXXXX")"
: "${IRSPEC_TEX:?Set IRSPEC_TEX to the approved irspec TeX directory}"
export TEXMFHOME="$scratch/texmf"
mkdir -p "$TEXMFHOME/tex/latex" "$scratch/tmp"
ln -s "$checkout/package" "$TEXMFHOME/tex/latex/nulabreport"
ln -s "$IRSPEC_TEX" "$TEXMFHOME/tex/latex/irspec"
export TMPDIR="$scratch/tmp" PYTHONDONTWRITEBYTECODE=1
export TEXMFVAR="$scratch/texmf-var" TEXMFCONFIG="$scratch/texmf-config"
export TEXMFCACHE="$scratch/texmf-cache" openout_any=a
mkdir -p "$TEXMFVAR" "$TEXMFCONFIG" "$TEXMFCACHE"
export PDFMD_CONFIG=off PDFMD_NO_PROMPT=1
export XDG_CONFIG_HOME="$scratch/config" XDG_CACHE_HOME="$scratch/cache"
export XDG_DATA_HOME="$scratch/data"
kpsewhich nulabreport.sty irspec.sty
```

Use the TeX recorder, for example `lualatex -recorder -interaction=nonstopmode
-halt-on-error report.tex` in the scratch copy. Read both `INPUT` paths
in `report.fls` to prove the build loaded the intended styles. A lookup by
itself only says what a fresh search could find. `\listfiles` is useful
when debugging which package version was loaded.

`bash tests/setup-sandbox.sh` provisions a fresh Debian-style sandbox when
installs are authorised. Check `fc-match "STIX Two Text"` and the installed
weights before trusting a render. Use `pdffonts report.pdf` to check
`STIXTwoText-Bold`. Missing dependencies, font substitution and engine
fallback can each invalidate a comparison.

```bash
bash tests/smoke-test.sh --quick
bash tests/smoke-test.sh --table-spans
bash tests/smoke-test.sh --chemical-options
bash tests/smoke-test.sh
```

The full smoke run has taken about 14 minutes, with split-file reports,
templates and snippets, and plot cache running alongside the other checks.
`--serial` runs the slow sections in sequence and has taken about 32 minutes
in total. `--quick` omits those three sections (about eight minutes measured
for the rest). Run the full suite for a package change before handing it over,
unless a current run sets a narrower gate. Run it as a background job you
can monitor. Bash reads the harness as it runs, so leave it alone until
that run finishes. Run the Python unit tests from the repository root:

```sh
PYTHONPATH=<irspec>/src python3 -m unittest discover -s tests -p 'test_*.py'
```

Use the selected irspec checkout for `<irspec>`. Use the actual module filename in place of `test_*.py`
for a focused Python check. See [the test guide](tests/README.md) for dependencies.

The harness checks three engines, physical landscape, pagination, the
footer badge (0.430 in wide, 0.490 in from the bottom, the same as the header) and feature cases.
`tests/smoke-hash.py` records passes in `TMPDIR` by input hash. A full
pass covers quick, and each slow section has a separate stamp. Add new
test inputs to the hash. Whole-line TeX comments are ignored. Use
`--force` after fonts or TeX Live change. `python3 tests/smoke-hash.py explain`
lists input changes.

Use `pdfmd --no-cache` for a layout verification and a pinned
`SOURCE_DATE_EPOCH` with `FORCE_SOURCE_DATE=1` when a fixture prints
`\today`. For a no-change gate build the same inputs against the baseline
and edited package with separate, verified TeX paths. Compare
`pdftotext -layout` and `pdftoppm -r 100 -png` page by page. For a layout
fix, examine the affected pages at higher resolution and check positions
and pagination around the change. `\flushbottom` can move a float many
pages away after a small change in vertical space.

## Rules that prevent regressions

- Keep the `eso-pic` header and footer. The physical landscape environment
  lives in irspec and swaps the page and text registers to produce a wide
  PDF MediaBox with upright furniture. Check `\textwidth`, `\hsize`,
  `\vsize` and `\columnwidth` together when changing landscape integration.
- Chemistry tables use a ruled grid. The filter defaults to booktabs
  with the caption above for other data tables. Course settings such as
  general chemistry and biochemistry can request grid with a caption
  below. Consider every Lua writer when changing cell alignment or spans.
  Inside `multicols` the `tabular` must fit the text column. Slides use their
  own writer.
- TeX alignment cells are groups, so the compound-row assignments that
  cross `&` are global. Check whether a compound exists in the wrapper
  before emitting its row. An outer conditional that skips inside a
  longtable alignment can corrupt the alignment scanner. Preserve the
  distinction between width redistribution and `chembleed`, which widens
  the whole table.
- Keep the house and LaTeX heading branches in step. Font loading order
  matters to chemfig and mhchem and to Markdown/direct-LaTeX parity.
  Measure the parity fixture with STIX Two and JetBrains Mono if changing
  fonts, Babel or the preamble. LuaLaTeX is the normal house engine.
- irspec owns plot kinds, spectra, gels, landscape and plot placement.
  The report's `\labsetup` forwards supported keys to `\irspecsetup`
  and supplies the report styling and wrap hooks. Keep the public plot
  names. The underlying `\labplot` and `\labstack` draw CSV data
  according to kind. Pixel-compare shared rendering changes and test
  both standalone irspec and report integration.
- In pgfplots, peak annotation commands use the recursive drawing loop
  in irspec. Expand per-trace colours and pgfkeys lists before delayed
  drawing reads them. `\nextgroupplot` ends the prior panel's group.
  Include settings read by a plot body in the picture-cache state so
  differently styled figures cannot reuse the same output. irspec owns
  the plot capture, while nulabreport uses its protocol for scheme replay.
- Check warm reuse, data invalidation and inherited fonts when touching
  the pdfmd cache. The smoke harness keeps its cache isolated.
- Regenerate `package/metadata/genchem-metadata.yaml` after editing
  `package/metadata/metadata.yaml`. Run `python3 scripts/make-genchem-metadata.py`
  and confirm with `python3 scripts/make-genchem-metadata.py --check`.
  Commit the generated copy with the source.
- Use `irspec session` for an instrument folder or the individual CLI
  commands described in irspec and the manual. Keep absorbance and
  transmittance explicit. The plain IR CSV is for plotting, whereas the
  archival one uses semicolons and decimal commas. Use `irspec palleros`
  for book crops, then `irspec digitize` or `irspec spectrum`. Preserve
  figure provenance and check the axis calibration and printed peak
  positions. `irspec gel all CONFIG` writes `gel.png` and `gel_labels.csv`.
  Keep measured calibration and manual assignments in the config.
- Put new compounds in the shared library with their sources. Review the
  PubChem guide for provenance and database lookup. The synthetic record
  in `parsed/` supports `tests/test_pubchem_index.py`, which runs the indexer
  in scratch. Leave the real cached JSON, CRC text and PDFs out of Git.
  `scripts/update.py` merges by declaration ID and bibliography key. Run
  its tests when changing either format. `sync` is a preview unless
  `--apply` is passed. It tracks release versions of entries and saves
  originals under `nulab-backups/` beside the user's data.

## Documentation and commits

For the behaviour you changed, update the manual's LaTeX source with
labelled `\ref` cross-references. After an approved layout change regenerate
the examples with `examples/build.sh` and use `docs/figures/make_figures.py`
to update affected vector crops. For verification only, run
`bash examples/build.sh --no-move`, which keeps the PDFs in scratch.
`--no-cleanup` retains the logs and auxiliary files. For a scratch manual
build, copy `docs/build-manual.sh`, `docs/nulabreport-manual.tex` and
`docs/figures/` into the same scratch directory and run the copied script.
It writes the finished manual beside its own source. Review the rendered
pages and log. Publish generated PDFs only when the run asks for them.

Use `v2.x.y` for numbered release tags and keep the package version in
`\ProvidesPackage` in sync with the numbered changelog entry for the package
change. The kit reads it from the style. Use a minor bump for a feature
and a patch bump for a shipped fix. A commit that changes only documentation, only
the chemicals library or only the bibliography gets no bump, no changelog entry and
no lettered entry (the author, 2026-12-13); its subject ends `(docs only, no version
bump)` or `(user data, no version bump)`. A commit that changes only tests or scripts
under `tests/` keeps the package version (`\ProvidesPackage`, the manual's author line)
and gets a LETTERED changelog entry under the current version (`## v2.3.9a`, then `b`,
`c`), with its `Pre-edit state` line (the author, 2026-12-14: the same rule in pdfmd,
nulabreport and irspec); only a shipped package change bumps the patch. Library data updates use the library's own workflow.

The subject of a commit with a version, lettered ones included, starts with it:
`v2.3.15: what changed`, `v2.3.15a: ...` (the author, 2026-12-23, the same in every
repository).

Keep one commit per requested item. Use the repository's default identity
and the exact co-author trailer supplied for the run as the last line.
Start each new changelog entry with `Pre-edit state: commit ` followed by
the pre-edit hash in backticks and a period. Wrap new entries by hand to
about 90 columns, with 100 as the maximum. Leave a compact record of what
was measured, which tests ran, discrepancies between baseline and edit,
and what is still unverified. Report decisions that need the author's input.

Pushes, tags and releases are the author's. Do not push, tag or publish; a
reviewed branch is landed locally by fast-forward and the author decides when
a version leaves this machine.
