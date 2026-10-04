# Examples

Every demo here compiles with the *real* package (not an extracted
snippet). Two kinds:

- **Standalone `.tex` files** exercise one macro family directly with the
  real `nulabreport.sty` and compile with your normal toolchain — no
  pandoc involved:
  ```
  lualatex some-demo.tex   # recommended (xelatex works but has no Bold STIX Two on
                           # macOS); needs fontspec, so NOT pdflatex
  ```
  (`irspectrum-demo.tex` inside `tools-walkthrough/` is the one exception
  that predates this convention's `pdflatex` note — it also needs
  xelatex/lualatex.)
- **`markdown-authoring-demo.md`** exercises the real markdown/pandoc path
  (`nulabreport.lua`, the two raw-LaTeX conventions), built the way an
  actual report is:
  ```
  pdfmd markdown-authoring-demo.md    # never bare pandoc -- see CLAUDE.md
  ```
  `metadata.yaml`, `nulab.bib` and `nulabreport.lua` in this folder are
  symlinks to the package's own copies (the real per-course convention,
  `docs/LOCAL-NOTES.md`); `preamble.tex` is a real file, also matching
  convention.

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
| `latex-quickstart.tex` (+ `latex-quickstart-latexheadings.pdf`) | **Writing a whole report directly in LaTeX**: every common construct once, with its markdown equivalent in the header, and the `headings=house`/`headings=latex` toggle (the second PDF is `lualatex "\def\HEADINGS{latex}\input{latex-quickstart}"`) |
| `tables-schemes-demo.tex` | `sidefigure`/`width=auto` around a chemfig structure, a chemfig scheme, `labtabularbt` vs. `labtabular` (the two table styles) |
| `markdown-authoring-demo.md` (+ `tex/scheme-demo.tex`) | An ordinary markdown table through `nulabreport.lua`, the `{=latex}` fence convention, the `\input{tex/...}` convention, citations |
| `tools-walkthrough/` | A real, runnable `tools/jdx_tool.py` → CSV → `\irspectrum` pipeline on a small honest synthetic JCAMP-DX fixture |

All synthetic data (the GC and titration CSVs, the JCAMP-DX fixture) is
clearly marked as such in each file's own header comment — none of it is
real instrument output, and none of it is presented as if it were. Real
instrument data is what `tools/` is for; see `docs/nulabreport-manual.tex`'s
Tools section for the real `.SPA`/`.RAW` workflows this folder doesn't
fabricate fixtures for.

See `docs/nulabreport-manual.tex` for the full reference these demos
accompany — most sections cross-reference back to the relevant file here.
