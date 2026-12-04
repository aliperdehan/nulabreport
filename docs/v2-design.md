# nulabreport v2 and irspec.sty: design

Approved by the author, 2026-11-25 (section 8 settled). STATE 2026-12-04: waves 0 to 3 are built and merged (v2.0.0, tag `v2.0.0`; the v1 layout is the tag `v1-final`); waves 4 to 6 are irspec's and the manual's. Implementation progress is in section 9. Decisions are dated; section 8 lists the
questions that were open, with their answers. The evidence behind it (file inventories with `path:line`, the map of every macro in the plot code) is
in Claude's notes as `survey-2026-11-25` and `plot-code-map-2026-11-25`; briefs for the executing agents quote what they need.

## 1. Goals

- The plot code lives once, in irspec, as `irspec.sty`; nulabreport depends on irspec, not the other way round. The generated
  excerpt (`irspec-ir.sty`, `tests/make-irspec-excerpt.py`) disappears.
- `irspec.sty` goes to CTAN by early 2027, so TeX Live 2027 ships it (and Overleaf some months later).
- It works without Python or shell escape: plotting from CSV in any engine; instrument files and automatic peaks through
  LuaLaTeX's Lua (after the spike in 5.4).
- A lean repository: only what a report build needs is on TeX's search path.
- v2.0.0 breaks compatibility with v1.x reports on purpose (the author, 2026-11-25). An old report is rebuilt with a
  v1 checkout.

## 2. Decided (the author, 2026-11-25)

- `package/` layout; the TeX link points at `package/` only.
- All plot code moves to irspec, with nothing kept twice (the six owners in 3.2).
- The library (`chemicals.tex`, `nulab.bib`) merges with the pubchem tooling; pubchem is no longer untouchable.
- `tools/` goes: the 15 forwarders and `tools/_superseded/` are deleted; `palleros_figs.py` moves to irspec; `tools/CLAUDE.md`
  merges into the root CLAUDE.md and irspec's.
- `backups/` (moved to the Trash 2026-11-25) and `_superseded/` are deleted; the two `.dotx` are in the author's Drive templates.
- Tests and builds never write into the checkout.
- D203 and D205: new reports use a course-level `.pdfmd/config.yaml` to select the kit and `.pdfmd/metadata.yaml`
  for shared author and instructor settings. Existing reports keep their v1 links. Steps 13 and 14 implement the chemistry scaffold and templates.
- TeX finds `irspec.sty` through irspec's link command and through nulabreport's kit fetching it from GitHub; CTAN later.
- irspec's GUI follows the Colophon pattern (designed separately).
- The physics mode landed on v1.x first (section 7, wave 0).

## 3. irspec.sty

### 3.1 What it contains

Everything in the plot ranges of `nulabreport.sty` v1.33.3: the gel figure (3035-3230), section 15 (3946-5631: setup, peak
labels, the kind registry, the six kinds, rendering, placement and `[H]` demotion, stacks, overlays, compare, stack pages and
their page hooks), the common pdfmd picture protocol and the plot capture of section 15b, the bare-caption machinery (from
1690-1772), the `landscape` environment (1377-1444) and the plot caption skip. The map shows that the "page" parts among these
(placement, stack pages, bare captions) have no user outside the plot code, so they move whole. About 2,100 of 5,984 lines.

### 3.2 The six things both packages use, one owner each

| Thing | Owner | How the other side gets it |
|---|---|---|
| `\labsetup` dispatcher | nulabreport | irspec gets its own `\irspecsetup`; plots stop registering in `labsetup` |
| `\LabIfSet` | nulabreport | its one plot use becomes etoolbox `\ifblank` |
| `landscape` | irspec | nulabreport (snippets, handouts) uses irspec's |
| caption skip | irspec (plot captions) | nulabreport's `captionskip` key sets it; the manual pair `\LabCaptionBegin/End` stays in nulabreport |
| colours | each its own | the trace colour is an irspec key; nulabreport keeps `nuirred`/`nugold` and passes `nuirred` |
| pdfmd cache wrapper | irspec | nulabreport's chemistry-scheme replay (chemfig) stays and calls it |

### 3.3 Hooks (irspec's plain default; nulabreport fills them)

- Before a float: default `\par`; nulabreport: `\LabEndWrap` (ends a side wrap, flushes deferred tables).
- Side placement of a gel figure: default a plain full-width figure; nulabreport: its `sidefigure`.

### 3.4 Names

Public names stay as they are (`\irspectrum`, `\chromatogram`, `\labplot`, `\labstack`, `\labpanel`, `\labstackpage`, the
`...page`/`...stack`/`...overlay`/`...compare` wrappers, `\gelfigure`, `\labdefineplotkind`, the kind names and keys).
Internal names (`\Lab@...`, `\l__nulab_...`) become `\irspec@...` / expl3 module `irspec` in a separate rename step after the
move, before CTAN. The v1 bug where the `headings` key overwrites `\Lab@hd`, a dimension the plot placement uses
(`nulabreport.sty:1097-1099` vs `:4797`, `:4829-4844`), disappears with the split.

### 3.5 Engines

The core (CSV + explicit peaks, stacks, pages) works in pdfLaTeX, XeLaTeX and LuaLaTeX. Reading `.SPA`/`.jdx` and picking peaks
in TeX (irspec roadmap 2b) uses LuaLaTeX's Lua, no shell escape; Overleaf's default compiler is pdfLaTeX, so the docs say to
switch it. The pdfmd picture cache needs LuaTeX and pdfmd, as today.

### 3.6 Where it lives, how TeX finds it

- Source of truth: `irspec/tex/irspec.sty` (hand-maintained, MIT like irspec; CTAN accepts MIT). The wheel carries a copy in
  `src/irspec/data/`; a test checks they are identical.
- `irspec tex link` puts `tex/` into the user's TEXMFHOME; pdfmd fetches it for nulabreport's kit (pdfmd D135); CTAN later.
- **Rule:** TEXMFHOME comes before TeX Live in TeX's search order, so a linked or fetched copy shadows a newer one from
  TeX Live. Both the link command and the kit fetch ask `kpsewhich` which `irspec.sty` (and version) the distribution
  already has, and stand aside when it is the same or newer; `irspec tex link --status` says which copy TeX uses.
- **Older copies on Overleaf (side agent's note, 2026-11-25):** Overleaf updates TeX Live about once a year, while irspec's
  Python (and the GUI's "copy the TeX code") changes with every release. So, from the first CTAN upload: public macros and
  keys are only ever added, never changed or removed (a retired one keeps working); exported TeX asks for the version it
  needs (`\usepackage{irspec}[YYYY/MM/DD]`, so an older copy warns); and the export can include its own `irspec.sty` to
  upload beside the code (a file in the project wins over TeX Live's copy).
- irspec's Python stops preferring `nulabreport.sty` (today `session.py:389` probes it): standalone output always uses
  `irspec.sty`; the house layout is reached through pdfmd and the kit. The emitters (`texout.py`, `spa_tool.py`, `gc_tool.py`,
  `ir_organize.py`, which write `\labsetup{furniture=false, captions=bare}` and `landscape` today) switch to `\irspecsetup` in
  the SAME wave that irspec takes ownership.

## 4. nulabreport v2 layout

```
README.md  CLAUDE.md  CHANGELOG.md          (CHANGELOG from docs/; CLAUDE.md includes the instrument and image workflows)
package/                                     <- the only folder linked into TeX's tree
  nulabreport.sty  nulabreport.kit           (includes latex-keys and picture-cache, folded in under D134)
  metadata/    metadata.yaml  genchem-metadata.yaml  prelab-metadata.yaml  phys-metadata.yaml
               nulabreport.lua  nu-labreport.csl  ieee.csl
  library/     chemicals.tex  nulab.bib  pubchem/ (fetch, index, SDS, CRC; caches)
  assets/  office/
templates/   (gains preamble.tex)   examples/   docs/   scripts/ (install, update, pack, generators)
tests/       (from dependencies/: smoke test, fixtures, checks)   vendor/ (fonts, chemfig)
```

- The format-2 kit selects `resources: [library, metadata, assets]` (D193), relative to the kit. pdfmd carries the
  literal compound-library input automatically. The kit holds the former sidecar's `latex-keys:` and
  `picture-cache:` blocks (D134). The installer switches the TeX link to `package/` in wave 3.
- The CHEM212L and CHEM220L scaffold writes `report.md` and `parts/`. It writes the two `.pdfmd/` YAML files in
  the destination only when the D212 ancestor lookup finds no existing config. The kit supplies the preamble, filter,
  bibliography and compound library.
- Each CHEM212L and CHEM220L template folder shares one `.pdfmd/` config and metadata pair across its single-file,
  dummy and empty templates. The optional templates archive includes those four YAML files.
- Hygiene: `test_style_regressions.py` and `test_pack.py` write to a temp folder; `examples/build.sh` and the manual build in a
  temp folder and copy the PDFs back; the smoke test drops the old `~/dev/python-projects/pdfmd.py` fallback; a test asserts
  that nothing under `package/` but the package's own files can be found by `kpsewhich` (no `.aux`, `.tex` leftovers).
- `update.py`, `pack.py` and `smoke-hash.py` follow the new paths.

## 5. Proof for every wave

1. Each wave is ordered move (identical output), then rename (identical), then features; never mixed in one commit.
2. Identical means the smoke test plus a pixel comparison of every example and every irspec standalone figure, before and after.
   The Wave 2 gate also compares extracted text. D215 permits layout changes for the kit conversions when report content
   and structure survive. D216 approves the CHEM220L inline header and its cover field and page-count changes. Step 12
   records the approved forwarder text changes against BASE.
3. **Each gate build proves which `.sty` TeX loaded**: its own TEXMFHOME or TEXINPUTS pointing at the worktree under test, and
   the loaded paths read from the `.fls` recorder file. Otherwise a v2 build could silently load the author's installed v1
   package and "match". For the folded helper blocks, also check which file pdfmd opened and verify the front matter
   and picture cache both with course-level kit selection and with a preamble that loads the package directly.
   The author's TeX link stays on v1 `main` until the switch commit of wave 3.
4. The Lua spike before roadmap 2b: a ten-line LuaLaTeX file that opens a small binary with `io.open` and prints one byte; the
   author compiles it on Overleaf with the LuaLaTeX compiler. Only if it works does 2b promise Overleaf.

## 6. pdfmd

- D134: pdfmd finds package helpers beside the `.sty` or in its `pdfmd/` or `.pdfmd/` subfolder. It checks standalone
  helpers first, then reads the blocks from a `.kit` or `<package>.kit` that names the package.
- D135: a kit may name dependencies (a GitHub release, version pinned) that pdfmd fetches at install time, never during a
  build, honouring the stand-aside rule of 3.6.
- D203/D205 and D212 (step 13): use `nulabreport:orgchem` for CHEM212L and `nulabreport:qca` for CHEM220L.
  The scaffold checks the destination and its ancestors for `.pdfmd/config.yaml`, through the first folder containing
  `.git` or through the filesystem root. pdfmd 3.34.483 carries shared instructor metadata into the orgchem cover.
  CHEM220L's shared metadata also selects the Word scheme and 1 pt table and caption spacing.

### Converting an old report

1. Build a legacy PDF for comparison. Work on a copy with the Markdown, parts, data, figures, TeX fragments and any
   customised bibliography or compound entries.
2. In the course or standalone report folder, create `.pdfmd/config.yaml` with `options:` and a two-space-indented
   `kit: nulabreport:MODE`. Choose `orgchem` for CHEM212L, `qca` for CHEM220L, `genchem` for CHEM101L or `prelab`
   for the checklist mode.
3. Put shared `author` and `instructor` in `.pdfmd/metadata.yaml`. Keep per-report fields such as `title`, `experiment`,
   `date`, `performed`, `group` and `unknown` in the report. For CHEM220L add the two course settings.

   ```yaml
   header-includes: ['\LabScheme{word}', '\labsetup{tableskip=1pt, captionskip=1pt}']
   ```

4. Compare the old preamble and defaults with the selected kit. Carry intentional local TeX settings into
   `header-includes` in their original order. Remove the package load and shared compound-library input that the
   kit supplies. Keep report-specific inputs, including any `tex/` files.
5. Remove the package-equivalent `metadata.yaml`, `nulab.bib`, `nulabreport.lua`, `chemicals.tex` and superseded
   `preamble.tex` from the copy, whether at the root or in `metadata/`. Remove `metadata/` if it is empty.
6. Run `pdfmd --no-cache --verbose report.md`. Compare cover fields, section order, figures, tables and captions with
   the legacy PDF. The orgchem kit drops the printed group when replacing the old inline form with its title page.
   The qca kit drops the instructor, course, section, unknown number and separate submission date from the old title
   page. Keep using the v1 tag `v1-final` for a report that loses content.

## 7. Waves

| Wave | Repo | What | Version |
|---|---|---|---|
| 0 | nulabreport v1.x | Physics mode (own small design after the author's "best reports" download) | v1.34.x |
| 1 | irspec | `tex/irspec.sty` from the plot ranges, hooks, `\irspecsetup`, emitters switched, `irspec tex link`; standalone handoff (done) | 0.4.x |
| 1a | irspec | Independent caption skips and appearance keys, with one version for the CLI and style (D218, done) | 0.5.0 |
| 1' | pdfmd | D134, D135 (parallel with wave 1) | 3.34.x |
| 2 | nulabreport v2 branch | Layout moves (identical), hygiene, `tools/` deleted, library merge | - |
| 3 | nulabreport v2 branch | Loads `irspec.sty` and removes duplicate plot code (built). Checkout integration is pending | v2.0.0 |
| 4 | irspec | Internal renames (identical), CTAN bundle: README, manual PDF, licence | Next minor |
| 5 | irspec | Lua readers and auto peaks in TeX (after the spike) | Following minor |
| 6 | both | Manual rewrite from the coverage table (331 items, 31 undocumented, 104 without example); irspec GUI design | - |

## 8. Settled questions (the author, 2026-11-25: "good" to every recommendation)

1. Public names: the `\lab...` names stay for CTAN; only internal names get the `irspec` prefix.
2. Plot keys in reports: nulabreport's `\labsetup` forwards `captions`, `captionskip`, the individual caption keys and
   `trace color` to `\irspecsetup`, so a report has one setup command.
3. The sidecar folds into `nulabreport.kit` (pdfmd D134).
4. The pubchem tooling lives in `package/library/` (its JSON caches are invisible to TeX).
5. The Overleaf spike passed: with the LuaLaTeX compiler, Lua's `io.open` read a binary file ("Read: 137 80 78 71"), so the
   Lua readers (wave 5) can promise Overleaf, with LuaLaTeX selected.

## 9. Progress (waves 2 and 3, merged as v2.0.0)

- step 4: Moved the shared preamble to `templates/preamble.tex` and updated its consumers.
- step 5: Moved the package files, assets, Office profiles and library into `package/` and declared the kit resource folders.
- step 6: Moved the test harness and fixtures to `tests/` and the bundled fonts and chemfig to `vendor/`.
- step 7: Moved the changelog to the repository root and updated its consumers.
- step 8: Build the examples and manual in temporary folders and copy back the finished PDFs.
- step 9: Resolve pdfmd from PATH in the smoke harness and fingerprint.
- step 10: Check the package-only TeX search path for leftover build files before consulting smoke stamps.
- step 11: Fold the pdfmd sidecar's helper blocks into `nulabreport.kit`.
- step 12: Replace the tool forwarders with irspec commands and remove their fallback copies. `palleros_figs.py` waits for the irspec step.
- step 13: Switch the CHEM212L and CHEM220L scaffold to the kit convention with inherited course settings. The CHEM220L dummy scaffold goes from 3 to 2 pages and the empty scaffold from 2 to 1 (D216).
- step N4.1: Isolate the gate’s TeX search path and verify the frozen irspec style through lookup and recorder files.
- step 14: Move the CHEM212L and CHEM220L Markdown templates to course-level kit settings and rebuild the CHEM220L Markdown reference with the inline header (3 to 2 pages, D216). CHEM212L renders identically. The CHEM220L dummy and empty templates follow the scaffold's approved 3 to 2 and 2 to 1 page counts.
- step 15: Read the Word profile's own path from pdfmd's writer variable, as pdfmd 3.34.432 and later pass it, so the cover logo comes back.
- step N4.2: Load irspec for reports and slides, forward plot setup and placement, and disable the retained v1 plot definitions.
- step N4.3: Remove the old plot, gel, landscape, caption and plot cache implementations and the excerpt generator. Keep the chemistry-scheme replay and report integration fixtures. `palleros_figs.py` waits for its separate move.
- step N4.4: Build v2.0.0 and document the irspec dependency and v1 migration. The live TeX link switch, merge to main and pushes are pending.
