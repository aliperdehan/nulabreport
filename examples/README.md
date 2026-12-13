# Examples

Every demo here compiles with the *real* package (not an extracted snippet).
The folder is laid out so the finished PDFs are all you see:

```
examples/
  *.pdf        the built demos (what the table below describes)
  README.md    this file
  build.sh     builds in a temporary folder and copies the PDFs here
  tex/         every source: the .tex files, the markdown demo, the CSVs,
               tools-walkthrough/, and the symlinks the markdown demo needs
```

## Building

```
bash build.sh                        # all of it (about 2.5 minutes)
bash build.sh ir-overlay-demo        # one demo (names without .tex)
bash build.sh --list                 # what there is
bash build.sh --no-cleanup           # retain the scratch build files
bash build.sh --no-move              # retain the PDFs in scratch
```

`build.sh` stages `tex/` in a temporary folder, uses `latexmk -lualatex` to
resolve references, and copies the finished PDFs to `examples/`. The scratch
folder is removed by default. The markdown demo goes through `pdfmd`, never bare
pandoc (CLAUDE.md sec. 5). It needs `latexmk`, `lualatex` and `pdfmd`; a demo
whose tool is missing is skipped, and the exit status is non-zero if any build
fails.

To retain the PDF and log for one build:

```bash
bash build.sh --no-move --no-cleanup tables-schemes-demo
```

- **Standalone `.tex` files** exercise one macro family directly with the
  real `nulabreport.sty`, no pandoc involved.
- **`markdown-authoring-demo.md`** exercises the real markdown/pandoc path
  (`nulabreport.lua`, the two raw-LaTeX conventions), built the way an actual
  report is. `metadata.yaml`, `nulab.bib` and `nulabreport.lua` in `tex/` are
  symlinks into `package/metadata/` and `package/library/`). The demo has its own
  `preamble.tex`. `tex/tex/scheme-demo.tex` is the fragment it pulls in with
  `\input{tex/scheme-demo.tex}`: the nested `tex/` is that convention, not a
  mistake.

`showcase/` is separate from the demos below. It holds one dummy report per style
(`orgchem`, `qca`, `genchem`, `biochem`, `phys` and the `slides` deck), each a Markdown
file built with `pdfmd`, and the page images in the top-level README come from it.
`bash showcase/build.sh` rebuilds the PDFs in a temporary folder. The prose and numbers
are invented. The two IR spectra in `ir/plain/` are the author's own scans.

Sources are named in the table below relative to `tex/`.

| File | Demonstrates |
|---|---|
| `ir-spectrum-demo.tex` (+ `resgent_plain.csv`, `ch1_plain.csv`) | `\irspectrum`, `\irspectrumcompare`, inside `landscape` |
| `ir-overlay-demo.tex` (+ `ch1_shifted_demo.csv`, synthetic) | **Overlay mode** (v1.25.0): `\irspectrumoverlay`, the third optional argument `[overlay]` of `\irspectrumstack`/`\irspectrumcompare`, `overlay colors`, and the `trace color`/`label color` keys on every IR macro |
| `chemicals-demo.tex` | `\chemicals`, `\chemical` (override, long form), `key[form]` concentration syntax |
| `prelab-demo.tex` | `prelab` package option, `\procstep`/`\proclist`/`\procheader`/`\proccleanup` (every key), `\prelabphysical`/`\prelabhazards` |
| `chromatogram-demo.tex` (+ `gc/*.csv`, synthetic) | `\chromatogram`, axis cropping, `\chromatogramstack`/`\chrompanel` |
| `plot-kind-demo.tex` (+ `titration_demo.csv`, synthetic) | `\labdefineplotkind` — defining and using a third plot kind end to end |
| `stack-page-demo.tex` | `\irspectrumpage`, `\chromatogrampage` (`next` and `[previous]` placement) |
| `peer-share-demo.tex` | `furniture=false`, `captions=bare` — a bare, report-free handout |
| `latex-quickstart.tex` (+ `latex-quickstart-latexheadings.pdf`) | **Writing a whole report directly in LaTeX**: every common construct once, with its markdown equivalent in the header, and the `headings=house`/`headings=latex` toggle (`build.sh` makes the second PDF with `lualatex "\def\HEADINGS{latex}\input{latex-quickstart}"` on the same source) |
| `tables-schemes-demo.tex` | `sidefigure`/`width=auto` around a chemfig structure, a chemfig scheme, `labtabularbt` vs. `labtabular` (the two table styles) |
| `markdown-authoring-demo.md` (+ `tex/scheme-demo.tex`) | An ordinary markdown table through `nulabreport.lua`, the `{=latex}` fence convention, the `\input{tex/...}` convention, citations |
| `split-report-demo/` (built to `split-report-demo.pdf`) | **A report in parts** (pdfmd v3.16.0): a front-matter-only `report.md` plus `parts/`, switched on by the shared `metadata.yaml`'s `parts: auto`; a `\ref`/`\cref` that crosses files, a `.moved` block, an `\input{tex/...}` written root-relative from inside a part. Try `pdfmd report#discussion` in that folder |
| `calibration-session-demo/` | **Calibration curve** (irspec 0.6.5): a session-format TeX snippet and synthetic CSVs included and cross-referenced in Markdown. Build on demand with `bash examples/build.sh --no-move calibration-session-demo` from the repository root. |
| `tools-walkthrough/` (built to `tools-walkthrough.pdf`) | A real, runnable `irspec jdx` → CSV → `\irspectrum` pipeline on a small honest synthetic JCAMP-DX fixture |
| `digitize-demo/` (built to `digitize-demo.pdf`) | **`irspec digitize convert --palleros` and `--omnic`** (v1.26.2): four SYNTHETIC spectra drawn by `make-images.py` (two imitate a printed IR plot, two a spectrometer window), each as original image / traced curve drawn back on it / enlarged detail / `\irspectrum` plot. `bash make.sh` in that folder redraws the images and regenerates the CSVs. |
| `spectra-demo/` (built to `spectra-demo.pdf`) | **`irspec spectrum ms`/`nmr` and the `ms`/`nmr` plot kinds** (v1.28.2): five SYNTHETIC figures drawn by `make-images.py` (an EI mass spectrum; three 13C; one 1H), each as original image / what the tool found on it / drawing. Every NMR drawing is the `\labplot` call the tool writes (`--tex-out`), `\input` here: both NMR label styles, the solvent callout, insets drawn inside the plot or as a plot of their own, the 1H integral curves and the multiplet table. `bash make.sh` in that folder redraws the images and regenerates everything. |
| `gel-demo/` (built to `gel-demo.pdf`) | **`\gelfigure` and `irspec gel`** (v1.31.38): a SYNTHETIC gel photo (`make_gel.py`, every band planted on one log10(kDa)-vs-Rf line) run through the tool, then shown with the default right-hand wrap, `place=l` with the ladder in the last lane (marks on the right), and `place=full`, plus an `arrow` label. `bash make.sh` in that folder regenerates `left/` and `right/` |

All synthetic data (the GC and titration CSVs, the JCAMP-DX fixture, the gel photos; also `digitize-demo/` and `spectra-demo/`) is
clearly marked as such in each file's own header comment — none of it is
real instrument output, and none of it is presented as if it were. Real
instrument data is processed by `irspec`; see `docs/nulabreport-manual.tex`'s
Tools section for the real `.SPA`/`.RAW` workflows this folder doesn't
fabricate fixtures for.

See `docs/nulabreport-manual.tex` for the full reference these demos
accompany — most sections cross-reference back to the relevant file here.
