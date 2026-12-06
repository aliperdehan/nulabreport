# Historical debugging lessons

These are the v1 lessons moved from sections 7–9 of CLAUDE.md. Report-local
paths and the historical observations are retained. See the [working guide](../CLAUDE.md)
for current rules and the [changelog](../CHANGELOG.md) for later fixes.

## 7. Lessons from the LR1-2 citation/layout session (2026-09-09)

Full detail is in `../CHANGELOG.md` v1.8.1/v1.8.2 (per-value provenance, exact
measurements). This section is only the parts that will bite the *next*
report too if you don't know to look for them.

- **A report-local copy of a shared file is the same trap twice now.** The
  [working guide](../CLAUDE.md) documents `nulabreport.lua` going stale as a `cp`
  instead of a symlink. The exact same failure mode hit `chemicals.tex`:
  `LR1-2/tex/chemicals.tex` was a silently diverged copy of this package's
  `../package/library/chemicals.tex`, so seven PubChem-verified numeric corrections made in the
  shared file had **zero effect** on the built PDF until the fork was found
  (`diff` against the master) and overwritten. `chemicals.tex`'s own header
  says "loaded automatically if it sits beside your report; otherwise
  `\input` it" — that "otherwise" is exactly the crack a stale copy falls
  through. Before trusting that a `chemicals.tex`/`nulab.bib`/`nulabreport.lua`
  edit actually changed a report's build: check whether the report folder
  has its *own* copy of that file, and `diff` it against the package's.
  This has now cost real time twice; a `diff`-and-warn step in
  `../tests/smoke-test.sh`, or converting these to symlinks like
  `../scripts/install.sh` already does for the package itself, would close it for good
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
  document (this package's default — see `../package/nulabreport.sty`) pushed LR1-2 from 23 to 24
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
  comment in `../package/nulabreport.sty` demonstrated the broken two-line form — the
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
  package's own `\DeclareSIUnit` additions at `../package/nulabreport.sty` follow
  the same principle for `\atm`/`\torr`/`\molar`); for prose Greek letters,
  use math mode (`$\alpha$`, `$\beta$`, `$\pi$`) instead, since math-mode
  symbols come from the math font and don't depend on the text font's
  Unicode coverage. Confirmed under xelatex specifically; not re-tested
  under lualatex/pdflatex, which may handle Unicode text differently.

## 9. Lessons from the prelab-mode session (2026-09-14)

Building `\chemical`'s two prelab siblings (`\prelabphysical`/`\prelabhazards`,
v1.13.0) surfaced one deep, genuinely surprising LaTeX gotcha — full technical
detail (a dozen-plus isolated MWEs, exact trace excerpts) is in
`../CHANGELOG.md`'s v1.13.0 "Fixed" entry; this is just the rule to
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

In v2.2.1 the direct commands gained a dispatcher. Its leading `\relax`
starts the first cell before the ID check runs. The check finishes before
the known or fallback row emits its alignment tabs. The list wrappers still
check and warn before the table opens.
