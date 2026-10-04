# Tools walkthrough: raw instrument file → CSV → `\irspectrum`

A real, runnable, end-to-end example of the `tools/jdx_tool.py` half of the
pipeline described in `docs/nulabreport-manual.tex`'s Tools section --
chosen because JCAMP-DX is plain text, so a small, honest synthetic fixture
can be hand-built and checked, unlike the binary `.SPA`/`.RAW` formats
(`spa_tool.py`, `gc_tool.py`), which are documented by exact command instead
of a fabricated binary file (see the manual's own note on this).

`synthetic_demo.jdx` is a 21-point synthetic JCAMP-DX file (a single broad
band centred at 3400 cm⁻¹, fractional 0–1 Transmittance) -- not a real
spectrum, built only to exercise the format honestly.

```bash
# 1. Decode the .jdx to the house two-CSV pair
python3 ../../../tools/jdx_tool.py convert synthetic_demo.jdx \
  --out csv/synthetic_demo.csv --plain-out plain/synthetic_demo.csv

# 2. Peak-pick the plain CSV
python3 ../../../tools/spa_peaks.py plain/synthetic_demo.csv --mode manual --peaks 3400
#   -> peaklist: 3400.0/60.0
#   -> ymin suggestion: 55

# 3. Build the demo PDF (irspectrum-demo.tex uses the CSV + peaklist above)
lualatex irspectrum-demo.tex
#    (or, from examples/:  bash build.sh tools-walkthrough  -> tools-walkthrough.pdf)
```

`csv/synthetic_demo.csv` is the archival CSV (semicolon-delimited, decimal
comma, descending, full range, untouched); `plain/synthetic_demo.csv` is the
plain CSV `\irspectrum` reads (comma/decimal-point, ascending, and --
because the source `.jdx` declared fractional 0–1 Transmittance --
rescaled ×100 to match this lab's own 0–100 %T convention, exactly as
`jdx_tool.py`'s own docstring describes).
