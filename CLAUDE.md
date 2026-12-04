# Working on nulabreport — a guide for future Claude sessions

You are looking at the author's lab-report house style: a LaTeX package plus
a pandoc filter that turns plain markdown into a PDF matching the Nazarbayev
University Department of Chemistry report format.

**Read `docs/nulabreport-manual.pdf` before changing anything.** It documents every
macro, the provenance of every measurement, and the traps. This file is about
*how to work on it*; the manual is about what it does. As of v1.21.2 the manual
is current and comprehensive (rebuilt from a full scan of every real report on
disk, §6 below) — its own "Changelog" section was removed in favour of
`CHANGELOG.md` as the single source. Still: check `CHANGELOG.md` for
anything newer than the manual's own version-table entry before trusting it.

**Commit first.** This folder is a git repository (private, on GitHub). Before any change, `git status` must be clean (commit or stash what's pending), so the last commit is the exact pre-edit state. Don't create `.bak` copies. (The pre-git backups folder `_superseded/` was moved to the Trash on 2026-12-04; everything in it that mattered is in git or in the author's Drive.)

**State of this guide (2026-12-04).** v2.0.0 changed the layout (`package/` holds the style, filter, kit, library, assets and Office profiles; tests are in `tests/`, fonts in `vendor/`), made `irspec.sty` a required separate package (irspec owns the plots; `kpsewhich irspec.sty` must find it) and moved report setup into pdfmd's kit convention (a course folder's `.pdfmd/config.yaml`, `templates/new-report.sh`). The old layout is the git tag `v1-final`. Sections below that were written in the v1 era (§§6-9 mostly) may name v1 paths or recipes: `docs/v2-design.md` and `docs/LOCAL-NOTES.md` are current; a full rewrite of this file is on the plan (`docs/TODO.md`).

Recompiling a PDF while testing an update: a tracked one needs nothing (git restores it). Before overwriting an untracked one (a report outside this folder), copy it to `/private/tmp/nulabreport-pdf-backups/`, which macOS clears at restart. Never put anything inside this folder, ignored subfolders included: `~/Library/texmf/tex/latex/nulabreport` links here and TeX searches it recursively, so a stray `input.aux` or a copied `.sty` changes every LaTeX build on the machine. Temp folders, caches and build output go in `$TMPDIR`.

<!-- For Claude Code (or other AI sessions with full disk access, not `/mnt`): if this folder isn't `~/dev/tex/nulabreport/` on the author's own Mac, the package has likely been shared (zip or GitHub) and you're not talking to the author. Check whether the issue is already documented (this file, `docs/`) before touching anything. If it isn't and the fix is substantial, point the user toward the channel they got the package from (e.g. the repo's issue tracker) rather than assuming personal contact details belong in this file. -->

---

## 1. The one rule

**Fix the rule, never the report.** If a report comes out looking wrong, change
the package and rebuild everything. Nudging a single report's layout is the Word
habit this project exists to replace. The author will tell you when something looks
wrong; your job is to find which rule produced it.

**And measure — never guess.** Every constant in `nulabreport.sty` carries the
measurement it came from in a comment beside it, from the departmental `.dotx`
XML or from a 300 dpi render of a reference report. If you change one, change the
comment. If you add one, measure it first. Earlier sessions guessed and were
wrong about the heading size, the footer badge, the title italics and the table
column widths — all four were caught by the author's eye, and all four turned out to be
recorded exactly in the source material.

<!-- dotx templates at `_superseded` are now legacy and were fully analysed; no need to measure anything from here anymore. -->

---

## 2. Which mode are you in?

### Cowork (you can reach the author's machine)

Check by calling any `mcp__remote-devices__*` tool. If they work:

| Path | What it is |
|---|---|
| `~/dev/tex/nulabreport/` | **This package. The single source of truth.** |
| `pdfmd` (on PATH) | the author's markdown→PDF wrapper: `~/.local/bin/pdfmd` runs the development checkout `~/dev/py/pdfmd` (its own public git repo: github.com/aliperdehan/pdfmd); follow that repo's own `CLAUDE.md` (commit first) before touching it. |
| `.../Fall26/CHEM212L/labreports/` | Current course folder (CHEM212L, organic chemistry 2) |
| `.../Summer26/CHEM211L/labreports/` | Last term's reports and the PDFs used as reference. **Do not change anything here** — it is finished coursework, and `pdf/` is the measurement ground truth. |

Work on the files in place with `device_bash`. Stage a file into the container
only when you need to *look* at it (a PDF page, an image) or need a tool the
Mac's sandbox VM lacks. Build and measure in the container, then write results
back with `device_commit_files`.

### Chat / project-knowledge only (you cannot see the author's disk)

You have whatever is in project knowledge plus whatever the author uploads. Ask them for
a zip of `~/dev/tex/nulabreport/`; that folder is self-contained. To render, you
also need the reference material only if you are re-deriving measurements — the
reference PDFs and the `.dotx` are **not** in the package and must be asked for
separately.

Set the sandbox up with `tests/setup-sandbox.sh`, verify with
`tests/smoke-test.sh`, then hand changed files back for them to drop in.
Do not assume anything in project knowledge is current — the package on their disk
is authoritative and this is under active development.

---

## 3. The loop for any change

```bash
bash tests/setup-sandbox.sh     # first time in a fresh container
# ... edit nulabreport.sty / nulabreport.lua ...
bash tests/smoke-test.sh --quick   # the edit loop: about 8 minutes (476 s measured 2026-10-16)
bash tests/smoke-test.sh           # everything; must pass before you show the author anything
```

The full run takes about 14 minutes with the slow sections side by side (828 s on 2026-12-04); one after another
(`--serial`, for debugging) it takes about 32 minutes (measured 2026-10-15). `--quick` leaves the three slow ones
(parts mode, templates and snippets, the plot cache) out. Run the full test as a harness-managed background job and never edit
`smoke-test.sh` while it runs (bash reads a script as it goes).

**It skips what has not changed (v1.28.10).** `tests/smoke-hash.py` hashes everything the test reads
(`package/ tests/ vendor/ examples/ scripts/ templates/ tools/`, pdfmd.py, irspec's source, the
pandoc/lualatex/python3 versions; whole-line `%` comments in `.sty/.tex/.cls` are dropped, nothing else is
normalised) and the run prints "Nothing the smoke test reads has changed since the ... pass: not running it" when the
hash equals a covering pass (a full pass covers `--quick`, not the other way round). Each of the three slow sections also has
its own stamp (core files + its own paths + its function and the harness text above `# ---- the three slow sections`),
so editing `templates/` reruns only that section and editing `nulabreport.sty` reruns all of them; a section is
stamped only when it printed an `ok` and no `FAIL`. `--force` runs everything; `python3 tests/smoke-hash.py
explain` says what changed since the last pass. Stamps live under `$TMPDIR`, keyed by checkout. Limits:
it cannot see an installed font or a TeX Live update, so use `--force` after one. Anything new the test reads must be
reachable from that hash (a new top-level folder goes in `TOP_DIRS`, a new slow section in `SECTIONS`), or edits to it
will be skipped as "unchanged". Measured 2026-10-16: full run with nothing cached 445 s on a quiet machine (782 s
while other jobs ran); the plot-cache section alone 350 s.

The smoke test builds `tests/LR_sample.md` with all three engines and checks the
things that have actually broken before: landscape pages are genuinely wide and
not `/Rotate`d, all engines agree on pagination, the compound library resolves,
citations render, and the footer badge measures 0.430 in wide sitting 0.683 in
above the page edge. It exits non-zero on failure.

Then **look at the output**, do not just trust the exit code. Render to PNG and
read the image:

```bash
pdftoppm -r 300 -png out.pdf pg
# then use the Read tool on pg-1.png
```

For a claim about geometry, measure it rather than eyeballing:

```python
from PIL import Image; import numpy as np
a = np.array(Image.open("pg-1.png").convert("RGB"))
# inches = pixels / 300
```

Bump the version in `nulabreport.sty` and add a `CHANGELOG.md` entry in the same
change. `\listfiles` in a test document prints the version actually in use,
which is how you tell a stale install from a real bug.

**TeX must resolve `irspec.sty`.** The house style depends on irspec
0.5.0 or later. Use `kpsewhich irspec.sty` to check the active copy, and the
TeX recorder to verify a build used the intended copy. Plot and gel
implementation changes belong in irspec.

**After any change to `package/metadata/metadata.yaml`, regenerate `package/metadata/genchem-metadata.yaml`** (`python3 scripts/make-genchem-metadata.py`)
and commit both in the same change; `python3 scripts/make-genchem-metadata.py --check` tells whether they agree, and the
smoke test fails when they do not. Never edit `genchem-metadata.yaml` by hand. (Commit `b3e246e` changed both by hand
and left them 2 comment lines apart, which the smoke test caught on 2026-10-27.)

---

## 4. Where things are, and why

| File | Contains |
|---|---|
| `package/nulabreport.sty` | Everything visual. Sections are numbered and commented; §2 holds the measured constants. |
| `package/metadata/nulabreport.lua` | Markdown tables → house-style ruled tables. pandoc 3 AST only. |
| `package/nulabreport.kit` | The format-2 pdfmd template kit (verified with 3.34.348). Its `resources:` folders are `library`, `metadata` and `assets`. Its `latex-keys:` and `picture-cache:` blocks also serve reports that load the package directly. Modes: `genchem`, `qca`, `orgchem`, `biochem` (v1.30.0), `prelab`, `phys`, `pres` (slides, v1.33.0: §2b of the `.sty`, its settings in the mode's own `metadata:`), each naming a package option and a metadata file of this folder, never a copy of one; the version is read from the `.sty`. Not a dotfile, because `pack.py` skips dotfiles. A new course mode, or a renamed metadata file, is an edit here. `pdfmd --kits nulabreport` checks it. |
| `package/library/chemicals.tex` | Compound library. Add compounds here, never inline in a report. |
| `package/library/nulab.bib` | Shared bibliography, mostly PubChem, keyed to the compounds. |
| `package/library/pubchem/` | Where `chemicals.tex` and `nulab.bib` get their values: PubChem JSON cache, CRC Handbook lookup, vendor SDSs, with their lookup/fetch scripts. Only scripts, docs and two small indexes are in git; the data is ignored (copyright, size). Read `package/library/pubchem/CLAUDE.md` before adding a compound. |
| `scripts/pack.py` | Zips the package small for a classmate or an AI agent (`~/Downloads/nulabreport-vX.Y.Z.zip`, ~0.7 MB): core files and CLAUDE.md by default, `--with tools,templates,...` or `--all` for more, `--list` for the groups. Reads git's file list, so ignored data (package/library/pubchem/) never goes in; never packs `.git`, `backups/`, `_superseded/`. |
| `package/metadata/nu-labreport.csl`, `package/metadata/ieee.csl` | Citation style: APA 7 with superscript bracket citations, and IEEE for prelab and physics. |
| `package/metadata/metadata.yaml`, `templates/preamble.tex` | Shared report defaults and the copyable preamble. |
| `scripts/install.sh` | Symlinks the folder into `TEXMFHOME` and the CSL into pandoc's data directory. Nothing is ever copied into TeX Live. macOS and Linux; on Windows it stops and points to `install.cmd`. |
| `scripts/install.cmd` | The Windows twin (plain cmd, CRLF): symbolic link, else junction (folders), else a copy with a `.nulabreport-copy` marker file and a loud "run me again after an update" note; `--uninstall`. Keep it doing what `install.sh` does. |
| `CHANGELOG.md` | Release history. |
| `docs/` | `TODO.md` (what is still open), `LOCAL-NOTES.md`, `nulabreport-manual.tex`/`.pdf` — everything that explains the package rather than building it. |
| `package/office/` | Office profiles, reference templates and their logos. |
| `package/assets/` | `nu-logo-black.pdf`, `nu-logo-gold.pdf`, `nu-logo.png` — found by `\LabLogoFile`'s bare-filename `\includegraphics` regardless of which subdirectory they sit in (kpathsea searches `TEXMFHOME` recursively; verified 2026-09-12). |
| `tests/` | Sandbox setup, smoke test (and its `LR_sample.md` fixture), and past measurement/comparison renders (`reference/`). |
| `vendor/` | Bundled STIX Two fonts and chemfig. |
| `scripts/update.py` | v1.23.0 . Helper for a classmate (or any second machine) to move to a new release without losing her own `chemicals.tex`/`nulab.bib`: `status`, `pull` (git or `--from DIR`), `sync <folders>` — an entry-by-entry merge (hers kept; the release's new entries appended; an entry she never edited follows a release correction, tracked by `.nulabreport-sync.json`). Dry run unless `--apply`, backups in `nulab-backups/`. Smoke-tested. Manual §2.4. |
| `tools/palleros_figs.py` | Extracts and prepares figure crops for digitising. The instrument and image commands live in irspec (see below). |
| `package/metadata/{genchem,prelab,phys}-metadata.yaml` | Course and mode variants of the shared metadata. **`genchem-metadata.yaml` is generated (v1.28.18): edit `metadata.yaml`, then `python3 scripts/make-genchem-metadata.py`; the smoke test checks it.** `prelab-metadata.yaml` is meant to be symlinked (not copied) into a prelab folder, per its own v1.15.0 changelog entry; `genchem-metadata.yaml` is in real use the same way (CHEM101L lab4's own `metadata.yaml` is a symlink to it). |
| `examples/` | One self-contained demo per feature family (v1.21.2) — standalone `.tex` files that compile directly with the real package (no pandoc), plus `markdown-authoring-demo.md` for the pandoc/`nulabreport.lua` layer and `tools-walkthrough/` for a real `tools/*.py` run. Since v1.25.1 the sources all live in `examples/tex/` and the surface holds only the built PDFs, the README and `build.sh`, which builds every demo (latexmk/lualatex, `pdfmd` for the markdown one), builds in scratch and copies the PDFs back (`--no-cleanup` keeps build files, `--no-move` keeps PDFs in scratch). Rebuild with it, never by hand-copying PDFs. See `examples/README.md`. |
| `templates/` | A minimal skeleton per course that has a real report on file (v1.21.2/v1.22.0) — CHEM101L, CHEM212L, CHEM220L, standard section order, each course's own real `\labsetup`/option convention, bracketed placeholder prose. Two forms per course: `report.md` (Markdown with `pdfmd`: CHEM212L and CHEM220L share the course's `.pdfmd/` kit settings, while CHEM101L uses its preamble and linked metadata, bibliography and filter) and `report-latex.tex` (pure LaTeX, no pandoc/`pdfmd` at all — for anyone writing directly against `nulabreport.sty` in an editor like VS Code; front-matter fields are set with plain `\renewcommand` instead of YAML). Since v1.25.3 CHEM212L and CHEM220L also have `parts-dummy/` and `parts-empty/` (report in parts: scaffold + `parts/`), used as source material by `templates/new-report.sh COURSE [dummy\|empty] DEST`. The scaffold inherits the course configuration or copies the course's two `.pdfmd/` YAML files into the destination. `templates/snippets/` holds paste-ready code per construct, built by `check.sh`. No CHEM341L template yet — no real report on file to draw its per-report form from (CHEM341L's Lab2, checked 2026-09-28, is still a Word `.docx`). |

### Instrument and image tools

Use `irspec session` for a folder of spectra, or the individual commands
`irspec spa`, `irspec jdx`, `irspec peaks`, `irspec digitize`, `irspec corr`,
`irspec a2t`, `irspec absorptivity`, `irspec gc`, `irspec vqud`, `irspec vspd`,
`irspec spectrum`, `irspec tlc`, `irspec gel` and `irspec scan`. Use the
irspec module docstrings for the file formats and the manual's Tools section
for report recipes. Plots read the plain two-column CSV. The archival IR CSV
uses semicolons and decimal commas. Keep absorbance and transmittance explicit
and use the scale of the trace when setting peak thresholds.

For gel measurements, `irspec gel all CONFIG` writes `gel.png` and
`gel_labels.csv` for `\gelfigure`. Keep the calibration and manual assignments
in the config. The synthetic gel checks exercise lane placement and known masses.

`tools/palleros_figs.py` prepares individual crops for `irspec digitize` and
`irspec spectrum`. Preserve each crop's provenance and verify its ruler and
printed peak positions before using the digitised trace. The demo recipes
under `examples/tex/` record the checks.

### Design decisions worth not re-litigating

- **eso-pic, not fancyhdr**, for the header and footer. fancyhdr latches
  `\headwidth` on the first page and silently dropped its whole centre slot on a
  resized page. This cost a lot of time to diagnose; do not switch back.
- **Physical page-register swap, not pdflscape**, for landscape. The real Word
  page is genuinely wide with no `/Rotate`; pdflscape turns the logo and footer
  sideways. `\hsize`, `\vsize` and `\columnwidth` must be reset alongside
  `\textwidth` — none of them follow it.
- **Ruled grids for Materials/Chemicals, booktabs for everything else** (as of
  v1.7.0, 2026-09-08 — this reverses the earlier "ruled grids, not booktabs"
  rule, which was too broad, not wrong: the Chemicals table half of it holds).
  `\chemicals{}`/`chemicalstable` still builds the full Word grid — the reference
  corpus's own Chemicals table is one, and it's a short reference lookup, not
  a run of data. Every markdown table the Lua filter converts now renders
  booktabs instead (`labtabularbt`: `\toprule`/`\midrule`/`\bottomrule`, no
  vertical rules, caption above rather than below). Decided by rendering the
  same real Chemicals table and the same real RF table from LR1-2 both ways,
  side by side, and asking — not guessed: a dense data table read as close to
  illegible fully gridded and cleanly in booktabs; the Chemicals table, tried
  booktabs the same way, did not benefit. See `CHANGELOG.md` v1.7.0.
- **`\usepackage` lives in `preamble.tex`, not `metadata.yaml`.** pandoc's
  `--include-in-header` replaces the `header-includes` variable rather than
  adding to it.
- **Alignment cells are groups.** `\chemical` is expanded at the start of a
  table cell, so its field assignments are global — a local one is undone by the
  first `&`.
- **pgfplots reads CSV directly, not R + tikzDevice.** This had only ever been
  settled in chat before v1.5.0. `\irspectrum`/`\irspectrumcompare` (§15) plot
  IR spectra straight from the `.SPA` parser's CSV — no external plotting
  dependency, no PNG/SVG to keep in sync with the data. The one real gotcha:
  neither plain `\foreach` nor `\pgfplotsforeachungrouped` can loop drawing
  commands inside an `axis` — both are broken for that in ways that were
  reproduced and are not hypothetical (see the comment above `\Lab@irpeaklist`
  in `nulabreport.sty`); a hand-rolled recursive macro replaces both.
- **Plot kinds, not per-technique macros** (v1.19.0). `\labplot`/`\labstack`
  do the plotting; a *kind* (`\labdefineplotkind`: CSV columns, axis
  defaults, `trough` or `apex` labels) is all that differs between IR, GC,
  and whatever comes next. `\irspectrum*` and `\chromatogram*` are
  wrappers. A new data type is one `\labdefineplotkind` line, not a copy
  of the float/stack/placement code, which is where every hard-won
  placement fix (§15 of the .sty) lives. Any change to the `ir` kind or to
  `\Lab@plotbody`/`\Lab@stackbody` must be pixel-diffed against the
  previous version (method: `CHANGELOG.md` v1.19.0).
- **Anything a plot macro decides per trace must be expanded where it is
  used, and per-panel state must be global** (v1.25.0 overlay mode, three
  separate bugs, full account in `CHANGELOG.md`). pgfplots builds an
  `\addplot` and replays `axis cs` `\draw`/`\node` only at `\end{axis}` /
  the next `\nextgroupplot`, so a colour in a macro is read after the *last*
  trace (use `\expanded{\noexpand\addplot[color=\Lab@tc]}`); a macro inside a
  pgfkeys option *list* is one key name, not expanded (put it behind
  `\expandafter{…}` or inline it with `\expanded`); and `\nextgroupplot` closes
  the previous panel's TeX group, so assign per-panel values after it or
  globally. The check that guards this counts nuirred text-show operations in
  the PDF (`tests/smoke-test.sh`), not pixels.
- **A multi-argument raw macro (`\irspectrum`, `\irspectrumcompare`) written
  bare in a report's markdown gets silently truncated by pandoc** — its
  markdown reader passes through an unknown `\command[opt]{arg}` only up to
  the first mandatory brace group; every argument after that is read back as
  plain text, braces and all, and breaks the paragraph the `pgfplots axis`
  needs. Always wrap the whole call in a fenced raw block:
  `` ```{=latex} ``  … `` ``` ``. See `CHANGELOG.md` v1.9.1 for the exact
  failure and why the LaTeX error it produces points nowhere near the real
  cause. If a report's build fails with an obscure LaTeX error pointing at a
  line that looks unrelated (a prose paragraph, a table row), reconstruct the
  actual document pandoc hands the engine before trusting the reported line:
  `pandoc report.md -o /tmp/full.tex -t latex --standalone
  --include-in-header preamble.tex --metadata-file metadata.yaml --citeproc
  --lua-filter nulabreport.lua`, then compile *that* file directly — pdfmd's
  own error output is truncated and doesn't show this.
- **A backslash LaTeX macro inside a double-quoted YAML front-matter value
  silently loses a letter, with no error.** `date: "\today"` prints "oday";
  `author: "A. Student \role{...}"` prints "A. Student ole{...}" — found
  building v1.21.2's `examples/`/`templates/` (the second one live in the
  manual's own front-matter example). A double-quoted YAML scalar processes
  C-style backslash escapes (`\t`=tab, `\r`=carriage return, ...), so any
  macro starting `t`/`r`/`n`/`b`/`f`/`v`/`a` is at risk. Single-quote it
  instead — `'\today'`, `'\role{...}'` — YAML single-quoted scalars have no
  escape processing at all. See `docs/nulabreport-manual.tex`'s
  troubleshooting section.
- **`preamble.tex` must read `\input{chemicals}`, never `\input{tex/chemicals}`,
  unless a report deliberately wants its own forked compound library.** The
  bare form resolves through the package's `TEXMFHOME` symlink to the one
  master copy; the `tex/`-prefixed form reads a report-local file that a new
  report folder won't have, and this exact mistake has broken two different
  reports now (LR1-2 in v1.8.1, LR3 in v1.9.1).

---

## 5. Helping the author develop it

The author is a chemistry student, not a LaTeX developer, and should be able to
explain how their own reports were produced. That shapes how to help:

- **Explain the mechanism, not just the fix.** He catches real problems by eye
  and wants to know why they happened.
- **Keep the markdown boring.** Every piece of raw LaTeX a report needs is a
  failure of the package. When they have to write `\begin{...}` for something
  common, that is a feature request.
- **Show them the render.** They judge visually and are usually right. Send a
  cropped PNG of the part in question rather than describing it.
- **Say when something is unverified.** `tests/setup-sandbox.sh` installs
  the real bundled STIX Two family (see §6), so a freshly set-up sandbox is
  font-faithful — but always verify a sandbox has actually run that script
  (`fc-match "STIX Two Text"` should resolve to a bundled file, not a
  substitute) before trusting a render, and never build against a hand-rolled
  `pandoc` command as a stand-in for `pdfmd.py` (see §7, 2026-09-09): the
  wrapper injects the title-page frontmatter (`\LabExperiment`,
  `\LabPerformed`, etc.) that a manual `pandoc --include-in-header=preamble.tex`
  invocation silently omits, which reads as a real build defect (a missing
  Performance Date line) when it is only a verification-methodology gap. A
  change is not proven until it has been built the same way the author builds it
  and, ideally, on their machine.
- **`pdfmd.py` is an extension of pandoc, not a thin CLI wrapper around
  it — never treat a bare `pandoc` invocation as an equivalent substitute,**
  reaffirmed 2026-09-13. Past the frontmatter-injection gap above, it also:
  auto-discovers and orders a course's `metadata.yaml`/document-named YAML,
  auto-finds `preamble.tex`/`nulabreport.lua` beside the document, adds
  `--citeproc` by itself whenever it sees a `[@citation]`, retries with a
  fallback font on a missing-glyph warning, falls through its PDF-engine list
  on a real engine failure, and rewrites a YAML `header-includes: |` block
  into a raw fenced `{=latex}` block so pandoc's own Markdown parser doesn't
  mangle a literal `%` inside it. None of this runs under bare `pandoc`. Use
  `pdfmd` (or, from a non-interactive shell/tool that won't expand the author's own
  `pdfmd` alias, the full path `~/.local/bin/pdfmd`) for every real build. A bare
  `pandoc …` invocation is fine ONLY as a scratch probe of a single
  pandoc-level question — e.g. reconstructing exactly what pandoc hands the
  engine to chase a misleading LaTeX error (§4), or checking which of two
  Lua-filter code paths actually fired — and its output must never be shown
  to the author, compared against a `pdfmd` render, or used to judge whether a fix
  works; re-run the same check through `pdfmd` before drawing any conclusion.
- **Do not write their reports.** The package formats; the science, data,
  discussion and error analysis are theirs. See
  `INSTRUCTIONS_for_future_claude_LR.md` in project knowledge for how report
  *content* work is done, and `WORKFLOW_pandoc_pipeline.md` for what supersedes
  it.

---

## 6. Standing notes and open threads

The list of things still to do, decide or check is `docs/TODO.md`; read it
before starting new work. What follows is what to know before touching an area.

- `vendor/` bundles the full STIX Two family (Regular/Bold/Italic/
  BoldItalic) and the author's installed chemfig (v1.71, newer than apt's v1.66), as
  of 2026-09-08 — see `tests/README.md`. A sandbox with only Regular
  installed doesn't error, it silently substitutes Regular for every bold and
  italic request; that cost real time as a "styling bug" investigation on
  LR1-2 before someone checked the xelatex log instead of the .sty. If
  bold/italic ever looks flat in a sandbox render again, check
  `vendor/fonts/` has all four Text weights before suspecting a macro.
- **The smoke test was extended in v1.21.2, at the author's explicit
  request, alongside the manual/examples rebuild below.** It used to check
  only the essentials it was originally written for (engines, landscape,
  pagination, compound library, citations, footer badge); everything added
  since v1.5 — IR stacks/compare/page, chromatograms and plot kinds, prelab
  tables, `\procstep`, peer-share mode, `sidefigure`/`sidetable` — now has
  an automated, measured check too (not just "the build didn't crash"),
  additive to what was already there. See `CHANGELOG.md` v1.21.2 for
  exactly what each new check asserts.
- **`examples/` and the manual were rebuilt to publication quality in
  v1.21.2 (2026-09-28)** — the project this same bullet used to describe as
  not-yet-started. Driven by a full scan of every real report on disk
  (CHEM101L, 211L, 212L, 220L qca — CHEM341L has no report on disk yet) for
  actual feature usage, plus a full read of `CHANGELOG.md`. `examples/`
  now has one self-contained demo `.tex` per feature family (chemicals,
  prelab/`\procstep`, chromatograms, custom plot kinds, stack pages,
  tables/schemes, peer-share) plus a `tools-walkthrough/` and an
  `examples/README.md` index; per-course real-world usage lives as curated
  excerpts *inside the manual* (a few lines each, credited generically, no
  student names/grades/literal paths) rather than as full copied reports —
  a deliberate choice, confirmed with the author, over full copies or
  purely synthetic-only content. The manual gained a Tools section (every
  `tools/*.py` script), a component-versions table (see next bullet), full
  `\procstep`/`\prelabphysical`/`\prelabhazards`/`\irspectrumpage`/
  `\LabScanFigure` coverage, both real raw-LaTeX authoring conventions
  (the `{=latex}` fence and CHEM212L LR1-2's `\input{tex/fragment.tex}`
  style), and an expanded troubleshooting section. A new `templates/`
  directory (see §4) gives CHEM101L/212L/220L a blank starting skeleton,
  each in its course's own real convention. See `CHANGELOG.md`
  v1.21.2 for the full list.
- **One version number, in `nulabreport.sty`'s `\ProvidesPackage` line
  (v1.23.0).** `nulabreport.lua` no longer carries a version header (it
  used to be kept in lock-step; nothing ever read it). Bump rule: a change
  to `nulabreport.sty` bumps minor (new feature) or patch (fix); a change to
  anything else that ships in the package — `nulabreport.lua`, `scripts/update.py`,
  `tools/*.py`, the templates, `metadata.yaml`/`preamble.tex`, the manual —
  bumps **patch**; edits to `chemicals.tex`/`nulab.bib` (user data, merged by
  `scripts/update.py`) bump nothing. Each bump still gets a `CHANGELOG.md` entry.
- **v1.23.0 (2026-09-30), what to know before touching these areas.**
  (1) `headings=house|latex` is a macro pair, `\Lab@headings@house`/`@latex`,
  re-issuing the titlesec calls; a new heading level or a spacing change must
  be made in *both*. (2) `metadata.yaml` pins `pdf-engine: lualatex`: under
  xelatex on macOS the system STIX Two Text (a variable font) has no Bold
  face, so house headings silently render regular — found via `pdffonts`,
  not visible in the log. Check `pdffonts` for `STIXTwoText-Bold` after any
  engine or font change. (3) The manual's cross-references are `\ref`s to
  labels; never type a section number into it again (the typed ones had
  drifted: §4.14 pointed at the wrong subsection). (4) `update.py`'s merge
  parses `\DeclareChemical{id}{...}` and `@type{key,...}` blocks; if the
  format of either library changes, run the smoke test's `update.py` check.
- **v1.24.0: a plain-LaTeX document must match the markdown build, and a
  smoke-test check enforces it.** The cause of the old mismatch was pandoc's
  *template* (unicode-math + font features, microtype, emergencystretch, British
  babel), not the Lua filter; `nulabreport.sty` §0 reproduces it when pandoc is
  not the source. If you touch the preamble/font/babel loading, re-run the
  parity check (it needs the real STIX Two Text and JetBrains Mono, so it
  runs on the Mac, not in the sandbox). Set fonts *before* chemfig/mhchem load
  (the package does, at the top); a later `\labsetup{mainfont}` shifts the
  reaction display by ~1 px. **Manual figures** are vector crops made by
  `docs/figures/make_figures.py` from the examples' PDFs — after any layout
  change: rebuild `examples/` (`bash examples/build.sh`), run the script, rebuild the manual with `bash docs/build-manual.sh`, and look.
- **Rebuild cache (v1.25.3/v1.26.0; pdfmd >= 3.17/3.18).** `cache: {aux, plots}`
  under `pdfmd-options:` (commented out in `metadata.yaml`; `--cache`,
  `--cache-plots`, `--no-cache`, `--clear-cache`). It never skips a build and
  only carries LaTeX's `.aux` (and, for plots, stored PDFs keyed by a hash of
  the package, preamble and engine, plus the data files each plot read), so a
  change to the package shows in the next build. **Still, when you change
  `nulabreport.sty` or the Lua filter, or verify that a layout fix worked,
  build with `pdfmd --no-cache` (what the author's reports have always been
  built with) or `--clear-cache` first**, and say which you did. The smoke test
  runs with its own `XDG_CACHE_HOME`. `\Lab@plotbody`/`\Lab@stackbody`/
  `\Lab@overlaybody` are wrapped in §15b: a new variable those bodies read that
  a call's keys set must be added to `\Lab@pc@state`, or two calls that differ
  only in it will share a stored picture.
- **Split-file reports (v1.25.2; pdfmd >= 3.16.0).** `report.md` is a
  front-matter-only scaffold and `parts/NN-name.md` hold the text; `parts: auto`
  in the shared `metadata.yaml` switches it on, so no report carries any
  typesetting for it. Every path in a part stays relative to the scaffold's
  folder. A part built alone (`pdfmd report#discussion`) gets `pdfmd-partial` in
  the metadata: any Lua-filter pass that assumes the whole document (as
  `.moved` assumes `# Appendix`) must degrade on it, not fail. The feature is
  built into pdfmd's single-file path (`convert_one(extra_inputs=...)`), NOT its
  `-r/--report` branch, which skips Lua-filter discovery and more. Manual §4.21;
  smoke test "split-file reports". `LR1-2/metadata.yaml` is an old copy without
  the `parts: auto` line.
- **CHEM212L `LR1-2/tex/chemicals.tex` and `tex/nulab.bib` are live, currently
  forked copies of the shared master** (found scanning for the v1.21.2 work
  above) — missing roughly 230 and 1000 lines respectively of compounds/bib
  entries added since the fork happened. This is the exact trap this file's
  §4 already documents as having broken two reports (LR1-2 in v1.8.1, LR3 in
  v1.9.1) — LR3's own copies are clean (bare `\input{chemicals}`, real
  symlinks); LR1-2's regressed back to the forked state since.
  **Explicitly declined, not just deferred**: the author's own instruction
  (2026-09-28, alongside the v1.22.0 work) is that cloud-storage report
  folders are off limits for modification — only files under `~/Downloads`
  may be touched. Leave `LR1-2/tex/{chemicals.tex,nulab.bib}` as they are
  unless the author raises this again themselves.
- **`\labdefineplotkind` closed for the titration-curve case**: CHEM220L LR2's
  hand-rolled `tikzpicture`/`axis` pair is covered by the built-in `titration`
  plot kind (v1.22.0), see `CHANGELOG.md`. The CHEM341L calibration-curve
  gap and the missing `templates/CHEM341L/` are in `docs/TODO.md`.
- CHEM220L (quantitative analysis) has no instructor template; the `qca` option
  is our own design (revision waits on a graded report, `docs/TODO.md`).
- CHEM341L (biochemistry) issues a different form per report, so nothing is
  hardcoded: `\sample` and `\physical` plus ordinary markdown tables. Since
  v1.30.0 the `biochem` option is the Word form's own frame (running head
  "CHEM341L <term>", centred underlined title, `Name: ... ID: ...` line and rule, plain
  page number from page 2; no logo, badge or title page; headings numbered by the package, arabic `1.` / `3.1` (v1.30.3: never type a number into a biochem heading); the `word` colour scheme;
  `tablestyle: grid` from the kit with roomier cells) and needs `studentid:` in the front matter (`term:` is
  optional, else derived from `performed:`/`date:`). It was read off the PDFs of Labs 1 to 3,
  not measured from a `.dotx`: there is none for this course. Kit mode `biochem`.
- **A report folder must never hold its own copy of `nulabreport.lua`, `chemicals.tex` or `nulab.bib`** (v2: the kit
  supplies them, so a report folder needs none). A local copy silently goes stale after a package edit: in v1 a copied
  `nulabreport.lua` kept every build on the OLD filter logic and produced ruled-grid tables long after booktabs
  landed, and cost a debugging detour. If a report looks as if a package fix did not apply, `ls` the folder for
  such a copy first and `diff` it against `package/`.
- **A newer pandoc (confirmed with 3.11) clashed with this package on
  `xcolor`:** pandoc's template does `\usepackage{xcolor}` without options and
  `nulabreport.sty` then requests `[table]`, which raises "Option clash".
  Found while verifying v1.5.0; not fixed. Whether it is still live on pandoc
  3.12 is unchecked, see `docs/TODO.md`.
- **`device_bash`'s VM is a genuinely fresh sandbox, not a pre-provisioned
  copy of the author's Mac -- confirmed 2026-09-16 building the IR peer-share PDF.**
  It has no root (`sudo` is blocked by a "no new privileges" flag) and its
  egress allowlist blocks CTAN (`tlmgr` fails outright), so a missing LaTeX
  package there can't be installed. `pdfmd.py`/bare `pandoc` there also
  silently fall all the way through the engine list to `wkhtmltopdf`, which
  happily "succeeds" on a document full of LaTeX macros it can't render --
  don't trust a `pdfmd.py` OK on `device_bash` without checking which engine
  actually won. This doesn't contradict what §2 already says (it already says
  to build in "the container", not in the Mac's sandbox VM) -- it's here as a
  concrete confirmation plus the one gap found: `lmodern.sty` (pandoc's
  default template unconditionally wants it) is missing on a fresh Ubuntu
  noble TeX Live install even though `texlive-fonts-recommended` reports as
  installed; `tests/setup-sandbox.sh`'s `APT_PACKAGES` now includes
  `lmodern` explicitly. Recipe that worked: stage `nulabreport.sty`/`.lua`/
  `package/library/chemicals.tex`, `package/assets/` and `vendor/{fonts,chemfig}` plus the
  report's own `.md`+CSVs into the container, point `TEXMFHOME` at a scratch
  dir holding the staged package files (kpathsea finds them recursively, no
  symlink farm needed), install the bundled fonts there with `fc-cache`, run
  `apt-get install lmodern` if `kpsewhich lmodern.sty` comes up empty, then
  run `pdfmd.py` for real -- xelatex succeeded there on the first try once
  the font and `lmodern` were both in place.
- **Cowork review of the v1.21.2 manual (2026-09-28)** found it accurate against
  the source (versions table, reference tables, argument counts, the Tools
  section) and gave three problems: a `\procstep` keys-table cell overflowing
  the page, a personal `pdfmd.py` path in copy-paste examples, and no warning to
  delete `CLAUDE.md`/`LOCAL-NOTES.md` before sharing. They look fixed since;
  confirming the first on the rendered page is in `docs/TODO.md`.

---

## 7. Lessons from the LR1-2 citation/layout session (2026-09-09)

Full detail is in `CHANGELOG.md` v1.8.1/v1.8.2 (per-value provenance, exact
measurements). This section is only the parts that will bite the *next*
report too if you don't know to look for them.

- **A report-local copy of a shared file is the same trap twice now.** Open
  threads §6 already documents `nulabreport.lua` going stale as a `cp`
  instead of a symlink. The exact same failure mode hit `chemicals.tex`:
  `LR1-2/tex/chemicals.tex` was a silently diverged copy of this package's
  `chemicals.tex`, so seven PubChem-verified numeric corrections made in the
  shared file had **zero effect** on the built PDF until the fork was found
  (`diff` against the master) and overwritten. `chemicals.tex`'s own header
  says "loaded automatically if it sits beside your report; otherwise
  `\input` it" — that "otherwise" is exactly the crack a stale copy falls
  through. Before trusting that a `chemicals.tex`/`nulab.bib`/`nulabreport.lua`
  edit actually changed a report's build: check whether the report folder
  has its *own* copy of that file, and `diff` it against the package's.
  This has now cost real time twice; a `diff`-and-warn step in
  `tests/smoke-test.sh`, or converting these to symlinks like
  `install.sh` already does for the package itself, would close it for good
  — not done here, flagged for whoever next touches the build tooling.
- **Labelling a pandoc-rendered table for `\cref`/`\Cref`.** `nulabreport.lua`'s
  `Table()` puts a real `\caption{...}` inside `labtabularbt`/`longtable`, so
  it takes a `table`-counter label like any other — but pandoc's `{#tbl:id}`
  caption-attribute syntax does **not** reach it (verified with
  `pandoc -t native`: the attribute stays as literal caption text, the
  Table's `Attr` is empty, in the pandoc version installed here). What
  works: put a raw LaTeX span inside the markdown caption text itself,
  `` `\label{tbl:id}`{=latex} ``. `blocks_to_latex` (what `Table()` uses to
  render the caption) passes a `RawInline` straight through untouched, so
  this needed no Lua change. A `\chemicals{...}{caption}` table just takes
  `\label{...}` typed directly into its caption argument.
- **`\flushbottom` does not distribute a content change evenly, and checking
  only the final page count is not enough to know you've compensated it
  correctly — you have to check every page the cascade could have touched.**
  Adding one six-line bibliography entry near the end of a `\flushbottom`
  document (this package's default — see §2) pushed LR1-2 from 23 to 24
  pages. Two things went wrong trying to fix it the first time, both worth
  knowing about:
  1. The upstream cause (a new sentence added earlier in the report,
     introducing the Chemicals table) was drafted at two lines when it
     could have been one. Whatever's added *upstream* of a tight
     `\flushbottom` document costs more than its own height suggests, the
     same as content added at the point of overflow — a shift starting on
     page 6 had already knocked a figure off page 22 by the time the
     overflow surfaced on page 24. Shortening that sentence to one line
     (dropping a parenthetical cross-reference and a redundant clause) was
     worth far more than its two lines of height: it fixed the page-22
     regression outright and cut the downstream compensation needed nearly
     fivefold. **Before reaching for a compensating cut somewhere else,
     check whether the thing that grew can just be shorter.**
  2. Compensating purely by watching the final page count is not
     sufficient. `\flushbottom`'s page-filling glue only has a couple of
     points of stretch/shrink per heading to absorb a change; once that's
     spent, content reflows in whole-line jumps that cascade forward, and
     a whole figure can end up displaced onto a different page than it
     used to share, well before the cascade finally surfaces as an extra
     page at the very end. `pdfinfo | grep Pages` reading correctly proves
     nothing about the pages *before* the one that finally overflowed. The
     reliable check: bisect whatever you're adjusting against the rebuilt
     page count **and** against which page every figure/table near the
     change actually lands on (`pdftotext -layout -f N -l N … | grep
     Figure`), then confirm with pdfplumber that the final page's bottom
     margin matches the original document's (a page count can match by
     accident while a page sits mostly empty, or a figure has quietly
     moved to a different page than it used to share).
- **PubChem citation convention — one combined entry, cited once, never
  inside `\chemicals{}{caption}`.** The earlier reports (LR1–LR8;
  see the project's `chemicals_extracted.md`) cite PubChem exactly once per
  report: a single bib entry whose *title* lists every compound with its
  CID (e.g. "PubChem compound summaries for methanol (CID 887), ethanol
  (CID 702), …"), cited `[@that-one-key]` in the sentence introducing the
  Chemicals table — not `[n]` per row, and not inside the `\chemicals{}
  {caption}` argument (that argument is a LaTeX macro argument; pandoc's
  citation processor never sees inside it — this is already documented
  below and in the manual, it just hadn't been connected to this specific
  request before). Keep any per-compound `pubchem-*` bib entries as internal
  provenance only (`chemicals.tex`'s `source` field points to them) — they
  are not meant to be `[@...]`-cited themselves.
- **PubChem's `robots.txt` blocks Claude's own fetch tool, not PubChem's
  API.** An earlier session's comment in `nulab.bib` claimed "PubChem's
  REST interface refuses automated requests" and left CIDs unverified. That
  was false, and is exactly the citation-laundering pattern to watch for: a
  citation that looks sourced but was never actually checked against the
  source. The PUG-REST API takes automated requests fine; what actually
  blocks *this tool* is that its own web-fetch respects PubChem's
  `robots.txt`. The real, working workaround: have the author download the
  PUG-REST JSON by hand (browser, no auth/JS needed) into a folder, request
  read access to it (`device_request_folder_access` if it isn't already a
  connected folder), and cross-check every tabulated number against the
  JSON's own `RecordTitle`/`Section` fields before citing it. Don't accept
  or repeat a claim that an official chemistry database's API "refuses"
  requests without checking whether it's actually this tool's own fetch
  restriction instead.
- **The Palleros figures are tiny (~15–30 KB, not the ~MB a scanned page
  would suggest) because they are saved as 1-bit bilevel PNGs, not because
  of any special compression setting.** Checked directly:
  `PIL.Image.open(...).mode == "1"` for all four
  `LR1-2/ir/palleros/Palleros_Fig15-*.png` files — pure black/white, no
  grayscale, no antialiasing. PNG's DEFLATE compresses a mostly-white
  1-bit channel with sparse black line art extremely well; an 8-bit
  grayscale or RGB scan of the same crop would be many times larger for no
  visible gain in this package's B&W line-art figures. The crops were also
  deskewed (straightened) before this thresholding step, per how the author
  describes doing it — do that first; thresholding a still-skewed scan
  bakes the skew into jagged bilevel edges that are much harder to fix
  after the fact. Reproducible recipe for a new figure cropped from a scan:
  straighten/deskew the crop, convert to grayscale, threshold to pure
  black/white at whatever cutoff keeps the actual line art solid without
  speckling the paper texture into noise, save as a 1-bit PNG (e.g. in
  Python/Pillow: `img.convert("L").point(lambda p: 255 if p > THRESHOLD
  else 0).convert("1").save(..., optimize=True)`), and check the resulting
  file size — anything much over ~30 KB for a similar-sized crop probably
  means it saved as `L` or `RGB` instead of `1`.
- **A markdown line that is nothing but a complete, balanced-brace macro
  call becomes its own pandoc block, and that splits a caption.**
  `\LabCaptionBegin{figure}` alone on one markdown line, with the caption
  text starting on the next, is exactly this trap: pandoc's raw_tex
  extension parses the bare macro call as a standalone `RawBlock`, and its
  LaTeX writer always inserts a blank line between distinct blocks — which
  compiles to a real `\par`, splitting "Figure N." from the caption text
  onto two visibly separate lines. Confirmed with an isolated
  `pandoc -t latex` test on both phrasings, not assumed. It bit LR1-2 twice
  (both of its hand-written figure captions) because the macro's own doc
  comment in `nulabreport.sty` demonstrated the broken two-line form — the
  comment has been corrected, and now shows and explains the one-line form:
  `\LabCaptionBegin{figure} caption text...` then `\LabCaptionEnd` on its
  own line. General rule for any macro whose argument is itself markdown
  prose: never let the opening call sit alone on a line if pandoc's LaTeX
  writer will see it as raw TeX.
- **The chemicals table's `Q` columntype needed real column-width surgery,
  not another `chembleed` tweak.** `chembleed=0.35in` (set for LR1-2's
  preamble already) widens every column proportionally, but a handful of
  3-4-digit solubility values (K2CO3, butanone, ethyl acetate) still ran
  past the Solubility column's right rule into Flammability's first word,
  because `chemicals.tex` writes a solubility as one unbreakable siunitx
  run with no legal break point, and an `L{}` cell doesn't wrap or
  truncate an overlong run — it lets it protrude. Measured the exact
  overflow with pdfplumber character boxes before touching anything
  (3.3–5.7 pt past the rule), then moved width from Toxicity/Hazards to
  Solubility in the `Q` columntype itself (0.108→0.128 / 0.328→0.308,
  total still 1). `chembleed` and column-width reallocation fix different
  things — bleed grows the whole table, reallocation fixes one column
  crowding its neighbour — and this needed the second one.
- **Fixing wasted vertical space reflows a `\flushbottom` document forward
  by a visible margin, and that is the fix working, not a new bug.**
  After the caption-splitting and column-width fixes above, LR1-2's
  ferric-chloride-test paragraph moved from page 3 to page 2 and the
  Calculations heading from page 8 to page 7 — recovering the caption
  bug's spurious blank-paragraph space let earlier content fit sooner, and
  that shift cascades forward exactly the way §7's `\flushbottom` lesson
  above already describes, just running in the "gained space" direction
  instead of "lost space." Checked what that lesson says to check: the
  total page count held at 23, and the appendix layout tuned two entries
  ago (Figures 10/11/12 together on page 22, 13/14 on page 23) was
  unchanged. A local `\vspace` patch written to compensate for the old,
  buggy spacing (the author had one before `# References`, worked around a
  symptom of the same underlying bug) will double-compensate once the
  package-level fix lands and should be removed, not layered on top.

## 8. Lessons from the prelab4 pandoc/LaTeX session (2026-09-14)

A standalone (non-nulabreport) pandoc Markdown prelab — `LR4/prelab/prelab4.md`,
chemfig/mhchem/siunitx loaded ad hoc via its own `header-includes` — hit two
pandoc-parsing/font gotchas independent of this package's own code, but worth
keeping here since any future `[prelab]` mode or chemistry-heavy report in
this package will hit the identical traps.

- **A `\schemestart…\schemestop` (or any raw-LaTeX macro call) written as a
  plain Markdown paragraph gets silently rewritten by pandoc's Markdown
  reader, and chemfig's macros do not tolerate that.** A `%\ce{...}` comment
  line inside the scheme got escaped to `\%\ce{...}`, and a spurious
  paragraph break was inserted right before it — verified by generating the
  intermediate `.tex` (`pandoc file.md -o file.tex --standalone`) and
  inspecting it directly, not guessed from the compiler error alone. The
  paragraph break is fatal: chemfig's internal `\CF_addtomacro` cannot span
  one, so xelatex failed with
  `! Paragraph ended before \CF_addtomacro was complete.` Fix: wrap the whole
  scheme in a pandoc raw block, `` ```{=latex} `` / `` ``` ``, so pandoc
  passes it through byte-for-byte instead of reparsing it as prose. General
  rule: any multi-line raw-LaTeX macro call embedded in markdown prose
  (chemfig schemes, tikz pictures, anything with its own `%` or
  blank-line-sensitive syntax) belongs in a `{=latex}` fence, not bare in the
  body — `wrap_latex_header_includes()` in `pdfmd.py` already does exactly
  this same rewrite automatically, but only for a document's YAML
  `header-includes:` block, not for raw LaTeX sitting in the body.
- **A literal Unicode symbol typed straight into Markdown prose (µ, α, β,
  π, …) can render as a missing/dropped glyph under xelatex, not just warn
  about it.** `\qty{<5}{\um}`-style siunitx unit macros are fine, but
  earlier drafts that typed "µL"/"µm" literally, and prose that typed
  "α,β-unsaturated" and "π system" literally, both triggered
  `Missing character: There is no α/β/π in font [lmroman10-regular]:mapping=t`
  — and it wasn't cosmetic: `pdftotext` on the built PDF showed the
  character actually missing from the text, not merely re-rendered oddly.
  Fix: never type these as raw Unicode text in a pandoc→xelatex document —
  for quantities, always go through a siunitx macro (`\qty{250}{\uL}`; this
  package's own `\DeclareSIUnit` additions at `nulabreport.sty:932ff` follow
  the same principle for `\atm`/`\torr`/`\molar`); for prose Greek letters,
  use math mode (`$\alpha$`, `$\beta$`, `$\pi$`) instead, since math-mode
  symbols come from the math font and don't depend on the text font's
  Unicode coverage. Confirmed under xelatex specifically; not re-tested
  under lualatex/pdflatex, which may handle Unicode text differently.

## 9. Lessons from the prelab-mode session (2026-09-14)

Building `\chemical`'s two prelab siblings (`\prelabphysical`/`\prelabhazards`,
v1.13.0) surfaced one deep, genuinely surprising LaTeX gotcha — full technical
detail (a dozen-plus isolated MWEs, exact trace excerpts) is in
`CHANGELOG.md`'s v1.13.0 "Fixed" entry; this is just the rule to
remember so nobody has to re-derive it:

- **A macro defined via `\newcommand[n][default]` (or xparse's
  `\NewDocumentCommand`, tried too) whose OUTERMOST `\if`-family conditional
  evaluates FALSE, when called from inside a `longtable` row, corrupts
  e-TeX's conditional-nesting tracking — "Incomplete `\ifcsname`"/"Extra
  `\fi`", not a clean error pointing at the real cause.** This is NOT about
  `\multicolumn` (tested absent, still breaks), NOT about `\PackageWarning`
  specifically (any `\write`-side-effect macro breaks it, even bare
  `\typeout` — though that turned out to be a SEPARATE, second bug, not
  this one), NOT about nesting depth, NOT about `\@ifnextchar`-style
  optional-bracket peeking specifically (a pure mandatory-arg
  `\NewDocumentCommand{}{m}{...}` reproduces it too). The one variable that
  actually mattered in every test: whether the FIRST conditional token the
  macro body presents to the alignment scanner is one that must SKIP. A
  *nested* conditional skipping while the outer context is unconditional —
  exactly `\chemical`'s always-shipped mpbp-merge shape, since almost every
  real compound has no `mpbp` set — has never shown this and isn't expected
  to. Only "the outermost conditional's false branch IS the row" is unsafe.
  **The fix, not a workaround:** never let a table row macro decide
  existence for itself. `\chemical`/`\prelabphysicalrow`/`\prelabhazardrow`
  are now unconditional — they assume the id is valid and always render the
  known-chemical shape (with the safe nested mpbp `\ifx` intact). The
  existence check moved to the wrapper (`\chemicals`/`\prelabphysical`/
  `\prelabhazards`), inside its `\clist_map_inline` pass, OUTSIDE the table
  entirely, dispatching to a separate unconditional `\Lab@*@unknown` row
  macro when an id doesn't exist — proven safe because nothing there is
  inside a longtable's row-scanning context at all. Direct "long form"
  callers of the row macros (bypassing the wrapper) lose the nice fallback
  message for a typo'd id — `\Lab@ch@load`'s csname auto-vivification
  renders it as quietly-empty cells instead — flagged, not fixed further.
  **General rule for any future table-row macro in this package:** if it
  needs to test something and might render differently based on the result,
  do that test in the *caller* (the wrapper macro building the row list,
  never inside a `longtable`/`chemicalstable`-family environment), and keep
  the row macro itself either fully unconditional or nesting-only.
