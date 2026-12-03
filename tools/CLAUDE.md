# Working on nulabreport/tools — a guide for future Claude sessions

This folder holds standalone data-processing scripts that feed lab reports
built with the `nulabreport` package one level up, but aren't themselves
part of building a report. Read the package's own `CLAUDE.md` first (one
level up) for the loop that actually builds a PDF; this file is only about
the scripts in here.

**These scripts are meant to be reproducible without this project's Claude
Project/chat context.** Each one's own module docstring is the standing
instructions — the validated parser, every house convention, every gotcha
that's bitten a previous session — copied in full, not just referenced. If
you learn something new about one of these formats (a new file layout, a
convention the author states explicitly), the fix goes in the script's own
docstring, not only in this file or in chat.

## The spectroscopy tools now live in irspec (IR: 2026-10-16; GC and UV-Vis: 2026-11-14; image tools: 2026-11-15)

`spa_tool.py`, `spa_peaks.py`, `jdx_tool.py`, `ir_digitize.py`, `ir_organize.py`,
`ir_corr.py`, `absorbance_to_transmittance.py`, `absorptivity_to_absorbance.py`,
`gc_tool.py`, `vspd_tool.py`, `parse_vqud.py`, `spectrum_digitize.py`,
`tlc_contour.py`, `gel_tool.py` and `scan_clean.py` moved to the public `irspec` package
(`~/dev/py/irspec`, command `irspec`). Edit them THERE (its `src/irspec/`), never here. The file at each old path only forwards, so every
old command line, HOWTO recipe and `import ir_digitize` (`spectrum_digitize.py` uses
its helpers) keeps working: to irspec when it is installed or on `PYTHONPATH`, else to
the previous copy in `_superseded/` (the code as it was when they moved; it says so once on stderr).
The sections below still describe what each tool does and its gotchas; they are the
history, and irspec's README and module docstrings are the current source. The smoke
test's "spectroscopy tools forwarding" section checks the forwarding (and runs in `--quick`).
Not moved (out of irspec's scope): `palleros_figs.py`.
`parse_vqud.py` forwards to `irspec.vqud_tool` (the module name changed); its fallback
is still `_superseded/parse_vqud.py`. GC moved in irspec 0.3.0, UV-Vis in 0.2.3.

## Release chain: only after the author confirms it works

When a tool here is **added** or an existing one is **patched**, stop once
the code is written and tested yourself, show the author the result, and
**wait for their confirmation that it works as intended.** Do not start the
chain below before that — a tool that is later reworked would otherwise
leave a version bump, a changelog entry and a manual section describing
behaviour that never shipped.

Once confirmed, do all three in the same change, in this order:

1. **Bump the package version** in `../package/nulabreport.sty` (`\ProvidesPackage`
   line, with today's date), plus the version in the manual's title page and
   its version table (`../docs/nulabreport-manual.tex`). A new tool is a
   minor bump, a patch to an existing tool a patch bump, unless the author
   names a number.
2. **Add the entry** at the top of `../docs/CHANGELOG.md`: what changed, why,
   and how it was verified.
3. **Update the manual's Tools section** (`\section{Tools}` in
   `../docs/nulabreport-manual.tex`): a new subsection for a new tool, an
   edit to the existing one for a patch, and the end-to-end workflow if it
   changed. Rebuild the manual PDF (`latexmk -lualatex`) and confirm zero
   errors; delete the `.fdb_latexmk`/`.fls` it leaves behind.

Also keep this file's own entry for the tool current. Committing and
pushing happen only when the author asks.

## `spa_tool.py` — OMNIC `.SPA`/`.SPG` IR spectra

The main one. Three subcommands:

```
python3 spa_tool.py convert sample.SPA [--mode auto|manual] [--peaks ...]
python3 spa_tool.py plot sample.SPA --png out.png --svg out.svg
python3 spa_tool.py batch --manifest batch.json --out-dir DIR --md OUT.md
```

- **`convert`** — one `.SPA` → the house two-CSV pair (archival, full range;
  plain, clipped ≥650 cm⁻¹ at write time), plus a peak list (manual or
  automatic) formatted as `\irspectrum`'s own `wavenumber/label_y` argument,
  and a `ymin` suggestion. This grew out of `spa_peaks.py`'s original
  `.SPA`-only job and is still the one to reach for on a genuine `.SPA`
  file (same validated parser and CSV convention, plus the fixes below) —
  but `spa_peaks.py` itself has since grown a different, still-current job
  of its own (peak-picking `.jdx`/CSV inputs too); see its own section
  below rather than treating it as superseded.
- **`plot`** — the legacy matplotlib PNG/SVG path (house colour, inverted
  x-axis, hidden spines, editable SVG text). Only for the rare case
  pgfplots genuinely can't do something (arrows onto named bands), or work
  happening outside the pandoc/nulabreport pipeline entirely. Not the
  default — `\irspectrum` reading the plain CSV directly is.
- **`batch`** — several `.SPA` files → all their CSVs plus one ready-to-build
  peer-share Markdown document (`\labsetup{furniture=false, captions=bare}`,
  one continuous `landscape` environment, `\clearpage` between spectra,
  `height=6.8in`, correct front matter). This is what a session previously
  had to hand-write (see `dependencies/`-adjacent `ir_unknowns.md`-style
  files elsewhere in the author's folders) — `batch` generates it directly instead,
  which also means the LaTeX-escaping of axis labels/titles (`%` → `\%`
  etc.) can't be forgotten by hand a second time. **This script does not
  invoke `pandoc`/`pdfmd.py` itself, on purpose** — building the PDF from
  the `.md` it writes is a separate, explicit step with `pdfmd.py` (never
  bare `pandoc` — see the package `CLAUDE.md`), so the build stays in one
  place rather than being duplicated here.

### Two things worth knowing before touching this script again

- **Manual peak-picking finds the nearest *local* trough, not the deepest
  point in a ±15 cm⁻¹ window.** Earlier logic (still in `spa_peaks.py`)
  does a blind `argmin`/`argmax` over the whole window around a requested
  wavenumber. That's wrong when two real features sit closer than
  2×15 cm⁻¹ apart — confirmed on this lab's own Unknown 7 spectrum: asking
  for the shallow shoulder at 1605.4 cm⁻¹ with the old approach returns a
  point on the *slope* of the much deeper, unrelated band at 1624.7 cm⁻¹
  (19 cm⁻¹ away, well inside the window), not the shoulder's own local
  minimum. `spa_tool.py`'s `find_peaks_manual()` instead finds every
  genuine local extremum in the window (`scipy.signal.argrelextrema`) and
  picks whichever one is closest in wavenumber to what was asked for.
  Verified against Unknown 7's already-published peak list (all 20 peaks,
  every `label_y`) — now reproduces it exactly, including 1605.4/61.2,
  where the old whole-window approach does not. If you ever see a manually
  requested peak land somewhere that doesn't look like "near where I
  asked", this is the first thing to check.
- **Axis labels and titles are LaTeX-escaped before being written into a
  generated `.md`.** `"Transmittance %"` written unescaped into an
  `\irspectrum` call truncates the whole macro call at the `%` (LaTeX
  comment character) — an easy thing to get right by hand once and then
  forget the next time a document is generated instead of hand-written.
  `latex_escape()` in `batch()` handles this now; if you add a new
  templated field that pulls in file-derived text, run it through the same
  function.

Both of these were caught by testing `spa_tool.py` against Unknown 7's
already-known-good output (the actual reference: `ir_unknowns.md`, its
`plain/7_plain.csv`, and its `csv/7.csv`) before trusting it on anything
new — the same "measure, don't guess" rule the package CLAUDE.md asks for,
applied to a script instead of a `.sty` constant.

## `spa_peaks.py` — the cross-format peak-picker

Originally the `.SPA`-only predecessor to `spa_tool.py convert`. As of
2026-09-22 it does a different, complementary job instead of being purely
legacy: it is the one script that peak-picks **any** of the three formats
this folder deals with — `.SPA`, `.jdx`, or either house CSV convention
(archival semicolon/decimal-comma, or plain comma/decimal-point) — off one
CLI, auto-detected from the extension (and, for `.csv`, from the first
line):

```
python3 spa_peaks.py sample.SPA               # writes CSVs too (unchanged path)
python3 spa_peaks.py sample.jdx                # peak-picks only -- see below
python3 spa_peaks.py plain/SOMETHING.csv       # peak-picks only, no write
python3 spa_peaks.py csv/SOMETHING.csv         # archival form also read directly
```

Reach for this instead of `spa_tool.py convert` when the input **isn't**
`.SPA` — `spa_tool.py`'s own peak-finder is OMNIC/`.SPA`-only and always
assumes Transmittance troughs; `spa_peaks.py` now also handles a `.jdx`'s
own Absorbance axis correctly (searches for peaks pointing up, not
troughs — see below) and can re-peak-pick an existing CSV without needing
the original binary/`.jdx` at hand at all.

**Three things that changed 2026-09-22, all documented in the script's own
module docstring section 0 (read that before extending this further) — the
short version:**

- **A `.jdx` input is rescaled ×100 for peak-finding when it's fractional
  Transmittance** (WebBook's native 0–1 scale) — otherwise every default
  threshold/prominence value here (tuned for this lab's 0–100 %T scale)
  finds nothing. This is *not* the Absorbance↔Transmittance conversion
  `jdx_tool.py` correctly refuses to do; it's a within-Transmittance unit
  change, done only inside `spa_peaks.py`'s in-memory read, matching the
  same rescale `jdx_tool.py --plain-out`/`--plain-dir` now bakes into that
  compound's actual plain CSV (see below) — so the peak list's y-values and
  the plotted curve's y-values always agree.
- **An Absorbance-axis input searches for peaks, not troughs**, and the
  label offset goes *above* the band instead of below. Getting this backwards
  (the pre-2026-09-22 behaviour, inherited unexamined from the %T-only OMNIC
  case) finds the gaps between real bands on an Absorbance spectrum, not the
  bands — confirmed reproducing it on WebBook's propiophenone (`93-55-0-IR.jdx`,
  LR3), which is natively Absorbance.
- **`--threshold`/`--prominence`/`--gap`/`--step` are all NATIVE Y UNITS,
  and Absorbance's native scale (~0–1, sometimes higher) is nothing like
  %T's (0–100).** The %T-tuned defaults (`prominence=3.0`, `gap=5.0`,
  `step=5.0`) silently return 0 peaks (prominence far too strict) or
  collapse every label to the same offset (gap/step swallowing real height
  differences) on Absorbance data. The CLI now prints the window's own
  dynamic range and a suggested scaled-down set of flags whenever it
  detects an Absorbance input — use those as a starting point, then nudge.

`spa_tool.py convert` is still the one to reach for on a genuine `.SPA`
file needing its local-extremum-fixed manual mode (see below); the two
scripts are complementary, not one superseding the other, as of this
change.

## `jdx_tool.py` — JCAMP-DX (`.jdx`) IR spectra → CSV

For NIST WebBook (and similar) reference IR spectra, downloaded as
JCAMP-DX text files — a different format from the department's own OMNIC
`.SPA`/`.SPG` above, but feeding the same two-CSV house convention:

```
python3 jdx_tool.py convert sample.jdx --out sample.csv
python3 jdx_tool.py convert sample.jdx --name "2-BUTANONE"
python3 jdx_tool.py convert sample.jdx --out csv/X.csv --plain-out plain/X.csv
python3 jdx_tool.py batch jdx/ --out-dir csv/ --name-map cas_names.json
python3 jdx_tool.py batch jdx/ --out-dir csv/ --plain-dir plain/ --name-map cas_names.json
```

- **`convert`** — one `.jdx` → one archival CSV, same shape as a
  Spectragryph export (semicolon-delimited, decimal commas, descending
  wavenumber, full range, untouched). Add `--plain-out PATH` to also write
  the plain half of the two-CSV convention (comma/decimal-point, ascending,
  clipped ≥650 cm⁻¹) — added 2026-09-22, see below.
- **`batch`** — every `.jdx` in a directory → CSVs, all at once. Add
  `--plain-dir DIR` for the same plain-CSV output, one per compound, named
  `{name}.csv` (no `_plain` suffix — see the directory-convention note
  under "End-to-end workflow" below, this is the OTHER house convention
  from `spa_tool.py`'s `{stem}_plain.csv`, and both are real/current).

**The plain-CSV rescale (added 2026-09-22, folded in from what was
previously a report-local one-off script — do not go looking for that
script, it no longer exists):** WebBook `.jdx` Transmittance is fractional
(0–1); the plain CSV multiplies it by 100 so it plots correctly against
this lab's own OMNIC %T-scale (0–100) curves on the same axes. Absorbance
sources are never rescaled — there's no analogous 0–100 house convention
for Absorbance to rescale to. This only ever touches the **plain** output;
`write_csv()`'s archival CSV is always the untouched, as-decoded value, so
nothing about the original WebBook data is lost. Verified byte-for-byte
against the original one-off script's output before folding this in (see
`jdx_tool.py`'s own docstring sec. 5 for the exact check) — if you change
this rescale logic, re-run an equivalent diff before trusting it.

**Report-agnostic by design**: unlike `spa_tool.py`, this script carries
no hardcoded compound names or paths for any one report. A `.jdx`'s own
`##TITLE` is often IUPAC-ish (e.g. "1-Propanone, 1-phenyl-" for what a
report calls "propiophenone"), and its filename is typically just a CAS
number — so a report that wants its own names in the output passes
`--name-map some_report_dir/cas_names.json` (a small `{"<CAS>": "<name>",
...}` file living in that report's own folder, e.g. built from that
report's `links.md`), rather than this script guessing or a report
hardcoding a mapping into a copy of the script. **Pick a resolved name with
no spaces** (e.g. `CINNAMYL_ALCOHOL`, not `CINNAMYL ALCOHOL`) — it becomes
both a CSV filename and, unquoted, a `\pgfplotstableread` argument in the
generated markdown; an underscore is the house convention for a multi-word
name, matching every existing entry. First used by LR3's
`literature/webbook/` (WebBook references for IR-unknowns identification)
— that's also where the validating diff against a real Spectragryph
export was done; see the script's own module docstring sec. 1 before
changing the decode logic.

Same rules as everywhere else in this file: it refuses to guess at JCAMP
ASDF letter-compression (SQZ/DIF/DUP) rather than silently mis-decode it,
and the *archival* CSV never converts between Absorbance and Transmittance,
or between fractional and percent Transmittance scales — only the derived
plain CSV rescales fraction→percent, as documented above.

## `ir_digitize.py` — IR spectrum published only as an image → CSV

For a reference spectrum that exists only as a picture (first case: SDBS
plots served by ChemicalBook, LR6, 2026-09-28 — trans-cinnamic acid has no
WebBook IR). Writes the same two CSVs as `jdx_tool.py`, through
`jdx_tool.py`'s own writers:

```
python3 ir_digitize.py convert img/X.jpg --name X --out csv/X.csv \
    --plain-out plain/X.csv --overlay check/X_overlay.png \
    [--check "3067:52,3027:47,..."]      # typed from SDBS's peak table
```

- `--layout sdbs` (default) finds the box and axes from the image and
  refuses, naming the failed check, if the plot isn't SDBS-shaped;
  `--layout manual --box L,T,R,B --x PX=WN ... --y PX=%T ...` for any other
  %T plot.
- Every run prints calibration residuals and a redraw check (the curve drawn
  back over the trace, recall/precision ≥ 0.98, exit 2 otherwise). Look at
  `--overlay` too.
- Read the plot header's sampling line first: SDBS Nujol-mull spectra carry
  Nujol's own bands; prefer KBr disc to compare with ATR.
- SDBS's printed peak-table %T runs ~4 % below its own plotted scale, so the
  peak check's d%T sits around +2 by design. Validation numbers and why are
  in the module docstring, sec. 4.
- `--palleros` (book figures, `--x-ticks`/`--y-ends` typed from the figure,
  levels the tilt itself, `--check` = the band positions printed under the
  troughs, `--peaklist` prints the `\irspectrum` argument from them) and
  `--omnic` (OMNIC full-screen screenshots, red trace, tick labels read by
  tesseract with a majority-progression check) were added 2026-10-06; see
  module docstring secs. 5-6 for validation. Released as v1.26.2 (patch
  bump chosen by the author; changelog, manual and `examples/digitize-demo` done).
- `palleros_figs.py` (new, same date, same release) pulls Palleros figures out
  of the book PDF: `page`/`auto`/`crop`/`build`; docstring is the manual. The
  recipe in prose is `LR6/palleros/HOWTO.md`; the record of crop boxes is
  `LR6/palleros/figures.tsv`.

## `spectrum_digitize.py` — MS or NMR spectrum published only as an image → CSV

Now in irspec 0.3.6: `src/irspec/spectrum_digitize.py`, command `irspec spectrum`.
This path only forwards; edit the implementation in irspec.

For the Palleros MS, ¹³C and ¹H figures every CHEM212L report interprets
(v1.28.0 MS/¹³C, v1.28.1 labels, v1.28.2 ¹H and the book's layout). NMR: let
it write the whole `\labplot` call (`--tex-out`) and `\input` it; MS: paste
`--list-out`'s list into `\labplot[kind=ms]`.

```
python3 spectrum_digitize.py nmr img.png --show-rulers --overlay rulers.png
python3 spectrum_digitize.py nmr img.png --x-ticks 10:-1 --inset 7.8:-0.1 --inset 6.5:-0.1 \
    --solvent 7.26 --mhz 500 --protons 10 [--label-integrals] \
    --out csv/X.csv --tex-out nmr/X.tex --multiplets-out csv/X_mult.csv --overlay check/X.png
python3 spectrum_digitize.py ms  img.png --x-ticks 40:20 --y-ticks 0:10 \
    --out X.csv --list-out X.list --overlay check.png
```

- `FIRST:STEP` is the first *major* tick's value (printed or not) and the
  step between majors; never OCR'd. A CHECK line says when the first major has
  no number under it (the trap behind four wrong scales). Look at `--overlay`.
  Missing major marks keep the period detected from the minor-tick grid;
  the gaps between surviving majors do not redefine the scale.
  Fewer than two detected ticks gives a calibration diagnostic (exit 1).
- `--show-rulers` numbers the rulers; `--inset` values go in that order
  (rows top to bottom, each row left to right). Too few inset rulers found:
  the tool retries with shorter rulers, then with 2-tick ones (warned).
- Default `--inset-layout figure`: insets drawn inside the plot where the
  book has them, via the package's `inset={csv, box, peaks, options}` key
  (v1.28.2); `separate` gives one `\labplot` per inset. The call is written
  with the `--out` path as given: run from the report folder.
- ¹H: integral curves (hook-and-flat, S-curve, arc, floating) are found,
  measured and removed from the trace; stepped curves are split at their
  plateaus (not at a doublet's: 0.04 ppm / 20 Hz with `--mhz`); multiplets
  come from the inset covering them; `--protons N` gives integrals as H.
  Validated on the nine ¹H figures (docstring sec. 4): 9 of 9 pass the redraw
  check since v1.28.3. An integral the finders cannot pair is dropped by
  `drop_floating` (thin, wider than a line, floating over the spectrum,
  never falling left to right); this cleared Fig. 21.9's insets and Fig.
  15.3's 7.07-6.90 bar. Running the integral finders inside insets was tried
  and took real lines out of other figures' insets: don't. An inset whose
  pen reads > 2x the main's (an integral over most of it) takes the
  commonest single-run length instead. Limits: Fig. 21.9's =CH integral
  wrong (its end is in an inset box); a line an integral climbs straight up
  over (Fig. 21.18's 8.04) has an unreadable height. Putting the climbed
  stretch back was tried and stretched one line of Fig. 22.4's 6.45 doublet
  to its integral's top: don't.
- ¹H integral curves drawn back (v1.28.4): `NAME_integrals.csv` beside
  `--out` and `integrals=` in `--tex-out`, black over the trace; this is what
  makes the main axis read right, since the lines under a rise stop where it
  starts (as hidden in the book). Only when no axis had ink taken out by
  `drop_floating` (21.9 and 15.3 get none, with a message);
  `--no-integral-curves` to leave them out. The labels avoid them, so three
  figures' labels moved (21.6's 2.31, 21.18's two, 21.21's 4.00); 13C output
  is byte-identical. A label's "not fanned" test is `abs(lx - x) < 1e-6`, not
  `==` (2.31 came back as 2.3100000000000005 and missed its upright place).
- Solvent: ¹H looks within 0.04 ppm, not under an integral. The book marks
  some solvent lines and not others (21.15, 15.3 marked; 22.4, 21.3 not), and
  height does not tell them apart: `--solvent-style none` per figure.
- Labels: `--label-style follow` (default) or `top`, `--pitch` 3.8 mm,
  `--solvent-style arrow|label|none`, `--label-integrals` ('7.71 (1H)').
  Each axis's `ymax` covers its complete trace as well as its labels,
  including unlabelled TMS and solvent peaks.
- Clipped lines are read just below the cut and flagged `*`. The evidence is
  one DMSO-d6 benzophenone set (Xu et al., Molecules 2023, 28, 3031); the
  CDCl3 RSC values cited in v1.28.1 were never read (404). Docstring sec. 5.
- Changing `nmr_peaks`/the trace code: re-run the nine ¹³C figures and
  compare their `.list` files (only camphor's merged 43.3/43.1 line moved,
  43.31 → 43.36, in v1.28.2), and the ¹H set's `--multiplets-out`.
- Building against the branch before it is merged: pass `TEXMFHOME` at a tree
  holding this checkout's `nulabreport.sty`, or the installed one loads
  ("Unknown plot kind `nmr'").

## `absorptivity_to_absorbance.py` — QUANT-IR absorptivity → true Absorbance

NIST QUANT-IR gas-phase `.jdx` files (e.g. MTBE `1634-04-4-IR.jdx`,
LR6, 2026-10-06) have `YUNITS=(micromol/mol)-1m-1 (base 10)`: α = A/(c·L),
values ~1e-3. `jdx_tool.py` decodes them (as "Absorbance", untouched), but
they can't share an axis with real spectra and pgfplots dies with
`Dimension too large`. This tool does A = α·c·L and writes both house CSVs:

```
python3 absorptivity_to_absorbance.py jdx/X.jdx --name X_GAS \
    --out csv/X_GAS.csv --plain-out plain/X_GAS.csv (--peak-a 1 | --cl CL)
```

- The file never states c or L. `--cl` is the real product (µmol/mol·m);
  `--peak-a A` scales the strongest band to A (shape exact, height a choice —
  say so in the caption). Never invent a c·L.
- Then convert the plain CSV to %T with `absorbance_to_transmittance.py`
  (house convention: transmittance only, never plot Absorbance), and
  peak-pick/plot it like any %T spectrum (`ymin=`).
- Same session also taught `jdx_tool.py`: `XUNITS=CM-1`; sign-as-delimiter
  values (`23130-61334`); extra y decimals when the whole spectrum is < 0.01.

## End-to-end workflow: raw instrument file → finished PDF

Two real, current, and *different* directory conventions exist for this,
depending on whether the source is this lab's own OMNIC run or a WebBook
reference — both produce the same kind of `\irspectrum`-ready `.md`/`.pdf`
at the end, so don't be surprised the intermediate layout differs:

**A. Own `.SPA` files from an instrument session** (e.g. `LR4-5/ir/own-15.09/`,
`own-22.09/`) — one `spa_tool.py batch` call does everything except the
final PDF build:

```
python3 spa_tool.py batch --spa SPA/a.SPA SPA/b.SPA ... \
    --titles "Title A,Title B,..." --out-dir . --md session.md
python3 ~/dev/python-projects/pdfmd.py session.md      # never bare pandoc
```

This writes `csv/{stem}.csv` + `plain/{stem}_plain.csv` (note the
`_plain` suffix — this convention's own) for every file, auto-peak-picks
each one, and writes `session.md` with one continuous `\begin{landscape}`
block, `\clearpage` between spectra, and the correct bare-furniture front
matter — all in the order the `--spa`/`--titles` lists were given. Use
`--manifest batch.json` instead of `--spa`/`--titles` for per-file overrides
(`mode`, `peaks`, `threshold`, `prominence`, `distance`, `ymin`, `axis` —
see `spa_tool.py`'s own docstring). Titles are free text; parenthetical
qualifiers like `"Alcohol (stock)"` or `"Reagent (Wrong)"` are a real,
established convention for flagging a sample's role, not something to
avoid.

**B. WebBook `.jdx` reference spectra** (e.g. `LR4-5/ir/webbook/`) —
`jdx_tool.py` does the CSV half, but writing the `.md` is currently a
manual step (no `jdx_tool.py batch --md` equivalent exists yet — unlike
`spa_tool.py`, this is an open gap, not a design choice; folding a
`batch`-style markdown writer into `jdx_tool.py` the way `spa_tool.py` has
one would close it):

```
python3 jdx_tool.py batch jdx/ --out-dir csv/ --plain-dir plain/ --name-map cas_names.json
python3 spa_peaks.py plain/COMPOUND.csv           # peak-pick each one
# hand-assemble compound.md from the printed peaklist/ymin, same landscape
# template as (A) -- copy an existing one (e.g. LR4-5/ir/webbook/webbook.md)
# rather than retyping the frontmatter from scratch
python3 ~/dev/python-projects/pdfmd.py compound.md
```

`cas_names.json` is that report's own `{"<CAS>": "<name>", ...}` map (built
from that report's `links.md`); this directory's `plain/{name}.csv` has NO
`_plain` suffix (unlike convention A) — both suffix styles are real and
current, don't try to unify them into one report.

**Either way, the markdown template is the same shape** (copy it, don't
retype it by hand — every existing example, `ir_unknowns.md`,
`ir_15-09.md`, `ir_22-09.md`, `webbook.md`, agrees byte-for-byte on the
frontmatter):

```
---
documentclass: article
fontsize: 12pt
papersize: a4
lang: en-GB
mainfont: "STIX Two Text"
geometry:
  - margin=0.6in
header-includes: |
  \usepackage{nulabreport}
  \labsetup{furniture=false, captions=bare}
---

\begin{landscape}
\irspectrum
  [width=\linewidth,height=6.8in,ymin=<suggested ymin>]
  {plain/<name>.csv}
  {Transmittance \%}
  {<peaklist from spa_tool.py/spa_peaks.py's own printed output>}
  {<title>}
\clearpage
... (repeat per spectrum, \clearpage between, none after the last) ...
\end{landscape}
```

`ymin` can and does go negative (a genuinely strong band can trough well
below 0 %T once digitized/noisy) — use the tool's own printed suggestion,
don't clamp it to be "nicer". Always build with `pdfmd.py`, never bare
`pandoc` (see the package `CLAUDE.md` §5 for exactly why — frontmatter
injection, auto-discovery, citeproc, font fallback are all real gaps a bare
`pandoc` call has). Render the result to PNG (`pdftoppm -r 150 -png out.pdf
pg`) and actually look at it before calling the work done — check for
label collisions, a curve that runs off the top/bottom of the plotted
range, and that the page is genuinely landscape.

## `ir_organize.py` — raw IR session folder → tidy folder + PDF, one command

```
python3 ir_organize.py DIR [--dry-run] [--no-pdf] [--title STEM=TITLE ...] [--sort time|name] [--md-name NAME]
```

Files loose `.SPA/.SPG` into `SPA/`, `.jdx` into `jdx/`, everything else
(`.TIF`, Spectragryph `.CSV`, ...) into `other/`; writes `csv/` +
`plain/{stem}_plain.csv` (convention A) for every spectrum, a
`manifest.json` (titles/order/per-entry overrides, preserved on re-run —
edit it and re-run), `ir_<dd-mm>.md` and, through `pdfmd.py`, the PDF.
**Peaks live in `manifest.json`** as `"peaks": [[wavenumber, label_y], ...]`
(written by the first auto-pick; edit/add/delete there and re-run; a bare
number is snapped to the nearest local band; delete the key to re-pick).
Reuses `spa_tool.py` / `jdx_tool.py` / `spa_peaks.py`; no parsing of its
own. Idempotent; never overwrites. Absorbance `.jdx` gets no `ymin` and
range-scaled peak gates (auto peak-picking can miss a band at the plot edge
— use a manifest `prominence`/`threshold` override). Use `--dry-run` first on
an unfamiliar folder.

## `gc_tool.py` — Thermo Xcalibur `.RAW` gas chromatograms

Now in irspec 0.3.0: `src/irspec/gc_tool.py`, command `irspec gc`.
This path only forwards; edit the implementation in irspec.

Written 2026-09-26 for CHEM211L LR4 (TRACE GC Ultra, FID). **numpy only**,
no scipy (see Dependencies below for why that matters on the author's Mac).

```
python3 gc_tool.py info RUN.RAW                      # date, instrument, full GC method text
python3 gc_tool.py convert RUN.RAW --out csv/RUN     # csv/RUN.csv (Xcalibur shape) + RUN_plain.csv
python3 gc_tool.py integrate plain/RUN_plain.csv \
    --peaks "2.84=Methanol,3.02=Ethanol" --solvent "3.30=Acetone" \
    --baseline 2.5,4.5,6.6,8.0,8.5,8.97,9.6 --known "Methanol=6.67,Ethanol=13.33"
python3 gc_tool.py crop RUN.RAW --out plain/RUN_crop.csv --xmin 2.6 --xmax 9.6 \
    --correct --baseline ... --exclude 3.24-3.46
python3 gc_tool.py batch --manifest m.json --out-dir . --md gc.md   # peer-share doc
python3 gc_tool.py verify NEW.RAW xcalibur_export.csv              # new instrument/version?
```

- **The reader is reverse-engineered, not documented by Thermo.** It finds
  the data by a self-consistency check (a data pointer and an index
  pointer 20 bytes apart, whose index record repeats the point count), not
  by fixed offsets, because the header's name strings vary in length.
  Validated on five files (version 63). Any other version gets a warning;
  run `verify` against an Xcalibur CSV export before trusting it. GC-MS
  `.RAW` (many scans with spectra) is out of scope; use ThermoRawFileParser.
- **Two area methods, one set of peak windows**: triangulation (h × w½)
  and trapezoidal integration, both printed as markdown tables with
  area %, and known %/% error given `--known`. The **baseline** is the choice
  that matters most. The docstring's section 4 has the four modes and when
  each one is wrong. It also has the validation against LR4's own tables,
  which agree closely once the anchors sit on genuine baseline and one
  sits at the 8-min oven-ramp bend.
  Half-height interpolation requires bracketing samples on both sides.
  An overlapping peak with no crossing has unresolved (`nan`) width and
  triangulation area, excluded from triangulation percentages; its
  trapezoidal area remains available.
- **Integrate the file you plot.** The peak list's `apex_y`/`label_y` are
  on the plotted CSV's scale, so a cropped, baseline-corrected CSV needs
  its own `integrate --baseline none` run.
  Missing samples split the trace into independent finite segments. Peaks
  whose boundary search reaches a gap are omitted in auto mode; requesting
  one explicitly gives a diagnostic. Excluded time never contributes area.
- **Saturated peaks** (LR4 groups 4 and 5: 2.6 × 10⁷ and 7.3 × 10⁷ counts, real
  and also in the lab's own export): pass `--ymax`. The tool pins the label
  and adds `restrict y to domain*`; without that, TeX overflows on every
  label in the figure.
- **`batch` writes bare `\chromatogram` calls inside `\begin{landscape}`**,
  like `spa_tool.py batch`. The whole landscape block is raw to pandoc, so
  a `{=latex}` fence there would print literally.
- `--plot-size W,H` (cm) sizes label collision/headroom for a
  `\chromatogramstack` panel; `--landscape` for a peer-share page.

## `parse_vqud.py` — UV-Vis `.vqud`/`.vqum`/`.vqut` quantitation files

Now in irspec 0.2.3: `src/irspec/vqud_tool.py`, command `irspec vqud`.
This path only forwards; edit the implementation in irspec.

Shimadzu UVProbe/LabSolutions quantitation: `.vqud` data, `.vqum` method (parameters), `.vqut` template. OLE2
containers. Usage: `python3 parse_vqud.py input.vqud output_prefix` (CSVs: standard/sample, full and summary, and
`_calibration.csv`), `python3 parse_vqud.py info FILE` (a `.vqum`'s parameter list; a `.vqud`/`.vqut`'s history, stored
fit and tables). **Rewritten 2026-11-05 (v1.31.0):** the data is in `Column Configuration` (RowID-keyed records with
the full-precision double); `Column Data` is a partial cache and is not zipped by position any more. Everything
learned (the layouts, the calibration K1/K0 stored as doubles in `Calibration Curve/Properties`, the one stale cell
in the old CHEM341L file, what `qca7.vqud` vs `qca7_data.vqud` differ in) is in the script's docstring: read it before
extending. Needs `olefile`.

## `vspd_tool.py` — UV-Vis `.vspd` spectra → CSV (v1.31.0)

Now in irspec 0.2.3: `src/irspec/vspd_tool.py`, command `irspec vspd`.
This path only forwards; edit the implementation in irspec.

`info`, `convert` (`wavelength,absorbance`, ascending, what `\labplot[kind=uvvis]` reads), `peaks` (the picks made in
LabSolutions + the `ymax` for a window), `verify X.vspd X.txt` (against the instrument's text export; exit 1 on a
difference; run it on every new software version). Reverse-engineered from ONE file; the docstring says what is
decoded and what is not (the header flags, a %T file). Needs `olefile`.

**The next step:** GC and UV-Vis now live in irspec alongside IR. The planned GUI and reversal of the plotting
dependency (nulabreport v2) remain in `docs/TODO.md`, "Split the tools out".

## `tlc_contour.py` — TLC plate photo/scan → small black-line "contour" PNG

Now in irspec 0.3.7: `src/irspec/tlc_contour.py`, command `irspec tlc`.
This path only forwards; edit the implementation in irspec.

Turns a photographed or scanned hand-annotated TLC plate (pencil baseline,
solvent front, spot outlines) into a small (~20-30KB), pure black-on-white
PNG for a report figure:

```
python3 tlc_contour.py plates_scan.pdf --out-dir contour/
python3 tlc_contour.py plates_scan.pdf --out-dir contour/ --pages 1,3 --dpi 300
python3 tlc_contour.py one_photo.jpg --out contour/one_photo_contour.png
```

**Reverse-engineered, not recovered** (written 2026-09-22): the author previously
had a script that did this but no longer has it — only one input/output
pair survived (`LR1-2/photos/tlc_plate_scan.jpg` →
`tlc_plate_scan_contour.png`). This script's own module docstring section 2
is explicit about exactly what was *measured* from that one pair (the crop
margin, the PNG's own bit depth, the 0/255-only pixel values) versus what
was *chosen* because it's the most defensible approach to a step with no
surviving evidence either way (the illumination-flatten-then-threshold
binarization, section 1 step 3) — read that before assuming any part of it
is a byte-for-byte original. It reproduces the one surviving example's
overall shape and rough file size closely (not exactly) — see the smoke
test in the docstring's own section 2 before trusting a change to the
binarization step on a new plate.

For a PDF input, every page renders at the SAME `--dpi` (default 300),
never a fixed pixel width — this matters concretely for
`LR4-5/tlc/plates_scan.pdf`, whose third page (a narrower, taller plate)
has a genuinely different point-size than the first two (Adobe Scan
auto-crops each page to its own detected plate); forcing a common pixel
width would stretch one relative to the others instead of preserving their
real physical size difference.

**`--crop` defaults to `none` (no vertical crop at all), not the
tight-crop-between-two-lines behaviour it started with.** Found wrong the
same day by running it against the real target: an Adobe Scan PDF page is
already cropped to the document, so cropping *again* between the detected
baseline/front lines doesn't remove background (there isn't any) — it cuts
off real content instead. Confirmed on `plates_scan.pdf`: page 2's lane
labels sit just past the baseline and were being silently discarded, and
page 3's real solvent front sits at ~46% of the page's height (not near
the top), so cropping between it and the baseline turned a tall portrait
plate into a squashed, nearly-square crop that also lost the label region
past its baseline — the person who scanned it wanted the whole page kept.
`--crop lines` still exists and still reproduces the one surviving
raw-photo reference well (module docstring section 2) — use it ONLY for a
genuinely raw, uncropped photo with real background/margin around the
plate, never for an already-cropped scan. See the docstring's own section
4 for the full account of both failures.

Also has `--despeckle-min-px` (default 6, needs `scipy`): clears any
connected dark blob under that pixel count after binarizing, which removes
lone scan/sensor noise specks (confirmed present in both the Adobe Scan
renders and the one historical reference) without touching real strokes
(a real pencil line, even short, is a long connected run of many pixels).
Set to 0 to disable.

Needs `pdftoppm` (poppler-utils) on PATH for PDF input. Otherwise stdlib +
`numpy`/`Pillow`, plus `scipy` only if despeckling (skipped with a warning,
not a hard failure, if scipy isn't installed).

## `gel_tool.py` — SDS-PAGE gel photo → figure, bands, masses (v1.31.38)

Now in irspec 0.3.8: `src/irspec/gel_tool.py`, command `irspec gel`.
This path only forwards; edit the implementation in irspec.

Written 2026-11-12/13 for CHEM341L Lab 5 from `~/Downloads/Lab5/HANDOFF_gel_tool.md`. One JSON config holds every
hand-made choice; `python3 tools/gel_tool.py all CONFIG` (plain `python3`: scipy is in the user site, `-I` hides it).
Stages `straighten`, `lanes`, `bands`, `calibrate`, `figure`; outputs into the config's `out_dir` (refused inside
`photos/` or `sources/`), never deletes. Missing corners or ladder assignment are proposed INTO the config. Its
`gel.png` + `gel_labels.csv` are what `\gelfigure` reads. The docstring is the manual (sec. 4: measured on Lab 5).

- Every rule there replaced an obvious one that failed on the Lab 5 photo: well-bottom top edge (no hole filling),
  98th-percentile lane signal + lattice (empty lanes keep their numbers), per-lane front from the flanking gaps and
  origin = front - measured run, background from the gaps with the front closed over (dividing it out carved the
  25 kDa band), ladder assigned by POSITION and anchored on the blue-channel reference bands. Read the docstring
  before "simplifying" any of them.
- `ladder.fit` linear / quadratic / point-to-point: the choice is the report's (Lab 5's line bows ±22 %).
- The smoke test runs it on `examples/tex/gel-demo/make_gel.py`'s synthetic gels (planted masses must come back
  within 1 %, 0.22 % now). Re-run `bash examples/tex/gel-demo/make.sh` and the smoke test after any change.
- A second gel on another photo may need `blue_min` (pale gel) or `bands.origin` (when the run-spread warning fires).

## `scan_clean.py` — phone/camera scan cleanup

Now in irspec 0.3.9: `src/irspec/scan_clean.py`, command `irspec scan`.
This path only forwards; edit the implementation in irspec.

Straightens, crops, and contrast-cleans a phone photo of a paper page so it
reads like a flatbed scan, then writes a full-resolution PNG and a
size-budgeted JPEG. Usage:
`python3 scan_clean.py IN.png OUT.png OUT.jpg [--target-kb 195] [--min-paper-frac 0.30]`. Tuning
constants (`THRESH`, `MIN_RUN`, `MARGIN_FRAC`) are documented at the top of
the script; adjust those before rewriting the detection logic if it
mis-crops a page.

**A paper box under `--min-paper-frac` of the frame is distrusted (v1.31.1).** On a phone photo with a strong
shadow across the page (CHEM101L LR9, 2026-11-10) the row means stayed under `THRESH` everywhere except one band, so
`find_paper_bbox` returned `1097,2465,1897,2474` (9 rows) and the tool wrote a 3 KB JPEG without a word. Now a box
covering less than the fraction (default 0.30; a real page covers 0.8-0.95 of its frame; 0 turns the check off) is
named in a WARNING on stderr and the whole straightened frame is used. `find_paper_bbox` itself is unchanged (a
caller that imports it gets the old box); the check is `check_paper_bbox()`, called by `process()`. Smoke test:
"scan_clean.py", on synthetic pages.

**`--flatten` (v1.31.2, opt-in) is for a page with a shadow across it.** The default step 3 (one global
`autocontrast`, then brightness/contrast/sharpness) blackened the shadowed text of the same LR9 photos. `--flatten`
replaces that step with `flatten_paper()`: per channel, on a copy `--flatten-scale` (default 4) times smaller, a max
filter (grey dilation) `--flatten-dilate` of the cropped page's short side wide (default 0.044) and a Gaussian blur of
radius `--flatten-blur` of it (default 0.025) estimate the local paper white; the page is divided by it (floor
`--flatten-floor`, default 60), then levels `--flatten-black` 0.12 / `--flatten-white` 0.92 and `--flatten-gamma` 1.15.
It came from the prototype `flatscan.py` that a Claude session wrote while building an LR9 report (21 px and radius 12
on a quarter-size copy of a ~1900 px page, which the default fractions reproduce). Without the flag the output is
byte-identical to v1.31.1 (checked on the three LR9 photos and three synthetic pages). Per-channel division can leave a
faint colour cast where the shadow was (the prototype does the same). Smoke test: the same section, a synthetic
shadowed page (paper 235 falling to 105).

**The five level/scale numbers are options since v1.31.4** (the author, 2026-11-10: a number that changes behaviour is
a setting). They are the prototype's values, set by eye on the three LR9 photos, NOT measured; the help text says so.
Each keeps its named constant at the top of the script as its default (`FLAT_SCALE`, `FLAT_BG_FLOOR`, `FLAT_BLACK`,
`FLAT_WHITE`, `FLAT_GAMMA`) and `flatten_paper()`/`process()` take them as keyword arguments with those defaults, so a
caller that imports them is unchanged. Ranges, refused with exit 2 before anything is written: scale a whole number
>= 1; 0 < floor <= 255; 0 <= black < white <= 1; gamma > 0. Keep the levels plain Python floats: a NumPy float64 there
would make the float32 arithmetic float64 and change the bytes. With the defaults (given or spelled out) the PNG and
JPEG are byte-identical to v1.31.3 on the three LR9 photos; each option at another value changes the output. The smoke
section checks the spelled-out defaults, `--flatten-gamma 3` and a refused black above white.

## Dependencies

`numpy`, `scipy` (peak-finding, `gel_tool.py`; not `gc_tool.py` or `ir_digitize.py`, which are numpy-only; `ir_digitize.py` also needs `Pillow`), `matplotlib` (legacy plot mode and
`scan_clean.py`'s own image handling doesn't need it, but is listed
separately), `Pillow` (`scan_clean.py`, `tlc_contour.py`), `olefile`
(`parse_vqud.py`, `vspd_tool.py`; installed for the system python3 with `pip install --user --break-system-packages olefile`, 2026-11-05, at the author's request; `python3 -I` does not see it). None of these are unusual; a plain `pip install numpy
scipy matplotlib olefile Pillow` covers the folder. `jdx_tool.py` is
stdlib-only (`json`, `re`, `argparse`) — nothing extra to install for it.
`tlc_contour.py` needs `pdftoppm` (poppler-utils) on PATH for PDF input
specifically — a system binary, not a pip package (`brew install poppler`
on the author's Mac if it's ever missing; it was already present and used
throughout this session for other PDF→PNG rendering, so this is unlikely
to actually come up).

**On the author's Mac, the system `python3` is Homebrew's and is "externally
managed"** (PEP 668) — a bare `pip install scipy` (or numpy/matplotlib/etc.)
refuses with `error: externally-managed-environment`, confirmed
2026-09-22 running `spa_peaks.py`/`spa_tool.py` fresh. **Update
2026-09-28:** at the author's explicit request, scipy is now installed for
the system `python3` (`pip install --user --break-system-packages scipy`,
1.18.1), so the scripts here run on plain `python3` again; numpy and Pillow
were already there. On a machine without that, don't reach for
`--break-system-packages` on your own (pip warns it can break the Homebrew
install); ask, or make a throwaway venv and run scripts through it:

```
python3 -m venv /tmp/venv   # or anywhere outside the report/package folders
/tmp/venv/bin/pip install -q numpy scipy
/tmp/venv/bin/python3 spa_tool.py ...
```
