# Tests and build dependencies

These are the fixtures and bundled dependencies for building and checking
reports. The smoke test also requires TeX to resolve `irspec.sty`. Check
with `kpsewhich irspec.sty` and see the repository README for installation.
For an isolated run, expose only the chosen package and irspec styles in
the scratch TeX tree.

```
bash tests/setup-sandbox.sh    # install the sandbox prerequisites
bash tests/smoke-test.sh       # verify (builds and measures the output)
```

---

## What is already bundled

| File | Why it is here |
|---|---|
| `../package/metadata/nu-labreport.csl` | The chemistry report citation style. |
| `../package/metadata/ieee.csl` | IEEE Reference Guide version 11.29.2023, distributed under CC BY-SA 3.0. The CSL contains the contributor credits and license notice. |
| `../package/nulabreport.sty` | The house style. No external downloads at build time. |
| `../package/metadata/nulabreport.lua` | The pandoc filter. |
| `../package/library/chemicals.tex`, `../package/library/nulab.bib` | Compound and source libraries. |
| `../package/assets/nu-logo.png` | The university logo. |
| `../vendor/fonts/` | STIX Two Text + Math, full Regular/Bold/Italic/BoldItalic family — see below. |
| `../vendor/chemfig/` | the author's installed chemfig (v1.71) plus its `simplekv.tex` dependency and the package manual — see below. |
| `reference/` | Logo colour/scheme comparison renders from past decisions — provenance, not needed to build. |

---

## System packages

Verified by asking `dpkg -S` which package actually owns each `.sty` the style
loads, on Debian/Ubuntu TeX Live 2023.

| apt package | provides |
|---|---|
| `texlive-latex-base` | geometry, tabularx |
| `texlive-latex-recommended` | caption, eso-pic, etoolbox, float, fontspec, unicode-math |
| `texlive-latex-extra` | titlesec, cleveref, csquotes, enumitem, multirow, wrapfig |
| `texlive-science` | siunitx, mhchem, chemmacros |
| `texlive-pictures` | chemfig |
| `texlive-luatex` | lualatex — the first-choice engine |
| `texlive-xetex` | xelatex — the fallback |
| `texlive-fonts-recommended` | TeX Gyre Termes and Termes Math, the sandbox stand-in fonts |
| `pandoc` | must be 3.x — the Lua filter uses the pandoc 3 Table AST |
| `poppler-utils` | `pdftoppm`, `pdftotext`, used to verify output |

On a real TeX Live (not Debian's) the CTAN package names are the style names
themselves: `titlesec cleveref csquotes enumitem multirow wrapfig caption
eso-pic float etoolbox unicode-math fontspec siunitx mhchem chemmacros chemfig
geometry tabularx longtable xcolor hyperref`, installable with
`tlmgr install <names>`.

## Python packages

These packages are for checking output. The spectroscopy and image lanes need
irspec available to the test Python. From the repository root, run the unit
tests with the selected irspec checkout on the Python import path:

```sh
PYTHONPATH=<irspec>/src python3 -m unittest discover -s tests -p 'test_*.py'
```

Replace `<irspec>` with the checkout directory. For the 2026-12-06 fix run,
use `irspec-frozen-20261206` beside `nul204-20261206` in the original system
temporary directory. An installed irspec also works when it is the selected
copy. Modules that import irspec skip if Python cannot find it. The
calibration tests exercise `irspec.sty` through TeX. For smoke tests,
`IRSPEC_SRC` can also name the selected `src/` directory.

| pip package | used for |
|---|---|
| `pypdf` | page sizes and `/Rotate` — how a true landscape page is distinguished from a rotated one |
| `pillow` | pixel measurement of rendered pages, the method every constant in the style came from |
| `numpy` | scan, spectrum and geometry checks |
| `scipy` | `irspec gel` (peak finding) and its smoke-test section |
| `pdfplumber` | rules and word boxes of a built PDF (the split grid table check, v1.31.39) |
| `citeproc-py-styles` | ~2500 CSL styles offline. `nu-labreport.csl` is the `apa-numeric-superscript-brackets` style from this package; install it if a different style is ever wanted, rather than downloading one. |

---

## Fonts — bundled as of 2026-09-08

The reports use **STIX Two Text** for prose and **STIX Two Math** for
equations. `vendor/fonts/` carries the full family the author supplied (Google Fonts'
static-TTF distribution): `STIXTwoText-Regular/Bold/Italic/BoldItalic.ttf`
and `STIXTwoMath-Regular.ttf`. `setup-sandbox.sh` installs all five
automatically (`vendor/fonts/*.otf vendor/fonts/*.ttf`, so either format works — earlier
versions of this script only globbed `*.otf` and silently ignored a `.ttf`
family, which is exactly the trap below). The fonts are SIL Open Font
Licence 1.1, so keeping and sharing a copy is fine as long as the notice and
the licence text go with it: `vendor/fonts/OFL.txt` is that text (the STIX Fonts
Project's own, added 2026-10-16; irspec bundles the same three files with it).

**Before 2026-09-08 only `STIXTwoText-Regular.otf` was here.** That is not a
cosmetic gap: xelatex doesn't error or fall back to Termes when a *weight* of
an otherwise-present font is missing — it silently substitutes Regular for
every bold and italic request (`Font shape .../b/n undefined`, `/m/it`,
`/b/it`, one warning per shape, easy to miss in a long log) and carries on.
The result renders, looks plausible, and is quietly wrong: a caption meant to
be italic comes out upright, a bracketed tag meant to be bold comes out
plain. This is exactly what happened to LR1-2's Chemicals-table caption and
cost real time as a "styling bug" investigation before someone thought to
check the log rather than the .sty. If bold/italic ever looks flat again:
`grep -i "font shape" *.log` before touching any `.sty` macro.

If this folder is ever empty again (a fresh clone, fonts not yet supplied),
a sandbox build falls back to TeX Gyre Termes — close in metrics but not
pixel-identical, and now also not proof that bold/italic will even show up
right.

---

## chemfig — bundled and pinned, also as of 2026-09-08

`vendor/chemfig/` carries `chemfig.sty`, `chemfig.tex`, `simplekv.tex` (chemfig's
own dependency, sometimes missing from a minimal TeX Live) and the package
manual, copied from the author's real install. `setup-sandbox.sh` symlinks this
folder into `TEXMFHOME/tex/generic/chemfig-bundled`, which `kpsewhich`
resolves ahead of the system tree, so a sandbox uses the *same* chemfig
version the author's Mac does rather than whatever Debian happens to package.

**This isn't hypothetical — the two had already drifted.** apt's
`texlive-pictures` on this sandbox ships chemfig **v1.66**; the bundled copy
is **v1.71**. Every scheme built in a sandbox before this was bundled was
therefore rendered on an older chemfig than the one that will actually
compile it on the author's machine — worth knowing if a chemfig-drawn scheme ever
looks subtly different between a sandbox render and a real compile. If
`vendor/chemfig/` is ever missing or empty, `setup-sandbox.sh`
falls back to apt's `texlive-pictures` and says so.

See `chemfig-mechanism-diagrams.md` in `vendor/chemfig/` for the hard-won
debugging notes on reaction-mechanism diagrams specifically (bond angles,
`\charge` placement, curly-arrow bend direction, and the rest) — read it
before touching one, not after getting a strange render.

---

## Building without pdfmd

pdfmd is the author's wrapper. Inside a sandbox it may not be present, in which case
call pandoc directly — this is exactly what pdfmd assembles:

```bash
printf '\\renewcommand{\\LabExperiment}{9}\n\\renewcommand{\\LabGroup}{1}\n' > hdr.tex

pandoc report.md \
  --citeproc \
  --lua-filter=nulabreport.lua \
  --metadata-file=metadata.yaml \
  --include-in-header=preamble.tex \
  --include-in-header=hdr.tex \
  --pdf-engine=lualatex \
  -o report.pdf
```

Order matters in two places:

1. `--citeproc` **before** `--lua-filter`, so citations are already resolved
   when the filter renders table cells to LaTeX.
2. `hdr.tex` **after** `preamble.tex`, so a report's own settings override the
   course preamble. `hdr.tex` is what pdfmd generates from the front matter's
   `experiment:` and `group:` keys; write it by hand when running pandoc
   directly.

---

## Known environment traps

- **pandoc 2.x will not work.** The filter uses the pandoc 3 `Table` AST
  (`tbl.head.rows`, `tbl.bodies`, `cell.col_span`).
- **`tlmgr` cannot reach CTAN** from a sandbox; use apt.
- **`--include-in-header` replaces `header-includes`** rather than adding to it.
  This is why the `\usepackage` line lives in `preamble.tex` and not in
  `metadata.yaml`, and why pdfmd re-appends a document's own block.
- **`pandoc --version` reports the user data directory**; a bare
  `csl: nu-labreport.csl` resolves from `<that directory>/csl/`. A
  `bibliography:` does **not** resolve from there — it is looked up relative to
  the directory pandoc runs in, which is why each course folder gets a symlink
  to `nulab.bib`.
