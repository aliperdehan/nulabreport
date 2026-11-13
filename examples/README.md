# Examples

Every demo here compiles with the *real* package (not an extracted snippet).
The folder is laid out so the finished PDFs are all you see:

```
examples/
  *.pdf        the built demos (what the table below describes)
  README.md    this file
  build.sh     builds everything in tex/, tidies up, moves the PDFs here
  tex/         every source: the .tex files, the markdown demo, the CSVs,
               tools-walkthrough/, and the symlinks the markdown demo needs
```

## Building

```
bash build.sh                        # all of it (about 2.5 minutes)
bash build.sh ir-overlay-demo        # one demo (names without .tex)
bash build.sh --list                 # what there is
bash build.sh --no-cleanup           # keep the .aux/.log files (and pdfmd's backup/)
bash build.sh --no-move              # leave the PDFs in tex/ instead of moving them here
```

`build.sh` runs each build inside `tex/` with `latexmk -lualatex` (so
references settle on their own), deletes the auxiliary files, and moves each
PDF up to this folder. The markdown demo goes through `pdfmd`, never bare
pandoc (CLAUDE.md sec. 5). It needs `latexmk`, `lualatex` and `pdfmd`; a demo
whose tool is missing is skipped, and the exit status is non-zero if any build
fails.

To work on one demo by hand, from `tex/`:

```
cd tex
lualatex some-demo.tex   # recommended (xelatex works but has no Bold STIX Two on
                         # macOS); needs fontspec, so NOT pdflatex
pdfmd markdown-authoring-demo.md    # the markdown/pandoc layer
```

- **Standalone `.tex` files** exercise one macro family directly with the
  real `nulabreport.sty`, no pandoc involved.
- **`markdown-authoring-demo.md`** exercises the real markdown/pandoc path
  (`nulabreport.lua`, the two raw-LaTeX conventions), built the way an actual
  report is. `metadata.yaml`, `nulab.bib` and `nulabreport.lua` in `tex/` are
  symlinks to the package's own copies (the real per-course convention,
  `docs/LOCAL-NOTES.md`); `preamble.tex` is a real file, also matching
  convention. `tex/tex/scheme-demo.tex` is the fragment it pulls in with
  `\input{tex/scheme-demo.tex}`: the nested `tex/` is that convention, not a
  mistake.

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
| `tools-walkthrough/` (built to `tools-walkthrough.pdf`) | A real, runnable `tools/jdx_tool.py` → CSV → `\irspectrum` pipeline on a small honest synthetic JCAMP-DX fixture |
| `digitize-demo/` (built to `digitize-demo.pdf`) | **`ir_digitize.py --palleros` and `--omnic`** (v1.26.2): four real spectra (two Palleros figures, two OMNIC screenshots), each as original image / traced curve drawn back on it / enlarged detail / `\irspectrum` plot. `bash make.sh` in that folder regenerates the CSVs; the images are copies of the book's figures and of the instructor's screenshots (lossless .bmp → .png) |
| `spectra-demo/` (built to `spectra-demo.pdf`) | **`spectrum_digitize.py ms`/`nmr` and the `ms`/`nmr` plot kinds** (v1.28.2): five real Palleros figures (an EI mass spectrum; three 13C; one 1H), each as original image / what the tool found on it / drawing. Every NMR drawing is the `\labplot` call the tool writes (`--tex-out`), `\input` here: both NMR label styles, the solvent callout, insets drawn inside the plot as the book has them (the default) and as separate plots, and 1H with its integrals and multiplets. `bash make.sh` in that folder regenerates everything |
| `gel-demo/` (built to `gel-demo.pdf`) | **`\gelfigure` and `tools/gel_tool.py`** (v1.31.38): a SYNTHETIC gel photo (`make_gel.py`, every band planted on one log10(kDa)-vs-Rf line) run through the tool, then shown with the default right-hand wrap, `place=l` with the ladder in the last lane (marks on the right), and `place=full`, plus an `arrow` label. `bash make.sh` in that folder regenerates `left/` and `right/` |

All synthetic data (the GC and titration CSVs, the JCAMP-DX fixture, the gel photos; not `digitize-demo/` or `spectra-demo/`, which are real) is
clearly marked as such in each file's own header comment — none of it is
real instrument output, and none of it is presented as if it were. Real
instrument data is what `tools/` is for; see `docs/nulabreport-manual.tex`'s
Tools section for the real `.SPA`/`.RAW` workflows this folder doesn't
fabricate fixtures for.

See `docs/nulabreport-manual.tex` for the full reference these demos
accompany — most sections cross-reference back to the relevant file here.
