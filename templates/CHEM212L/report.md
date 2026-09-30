---
title: |
  Lab \#N: Experiment Title Goes Here
author:
  - 'A. Student \role{reporting, conducting}'
  - 'B. Student \role{conducting}'
date: "01.09.2026"
experiment: 1
course: "Organic Chemistry II"
section: "1 ChemLab"
instructor: "O. Instructor"
performed: "1 September 2026"
---

# Introduction

_[Placeholder: state the purpose of the experiment, the target
transformation, and its mechanism.]_

## Theory

_[Placeholder: mechanism/theory, with a numbered reaction if you refer back
to it by number:]_

```{=latex}
\begin{reaction}\label{rxn:main}
  \chemfig{R-CHO} ->[\ce{NaBH4}][\ce{CH3OH}] \chemfig{R-CH_2-OH}
\end{reaction}
```

_[...or, for a multi-step mechanism, keep it in its own file and pull it in
--- the real CHEM212L convention (docs/nulabreport-manual.tex, "Raw LaTeX
in markdown"):]_

<!-- ```{=latex}
\input{tex/scheme-mechanism.tex}
``` -->

# Materials

### Glassware

_[List glassware used.]_

### Equipment

_[List equipment used, e.g. IR spectrometer, melting-point apparatus.]_

### Consumables

_[List consumables used.]_

# Chemicals

Physical and hazard data for the chemicals used are summarised in Table 1
[@pubchem].

```{=latex}
\chemicals{acetanilide, water}
  {\label{tbl:chemicals}Properties of the chemicals used}
```

_[Replace the compound list above with the real ones used, adding any
missing entries to `chemicals.tex` first (never inline in a report) and,
for a per-report concentration, `key[0.11487~M]` -- see
docs/nulabreport-manual.tex \S4.3.]_

# Calculations

_[Placeholder: theoretical yield and any other worked calculations, with
numbered equations for anything referenced in the Discussion.]_

| Quantity                    | Value |
|:-----------------------------|------:|
| Mass of the empty vial, g   | _0.000_ |
| Mass of vial and product, g | _0.000_ |

: Masses recorded and the yield calculated from them

# Discussion

_[Placeholder: whether the product was obtained, its IR/melting-point
evidence for identity, and the error analysis. Add the IR spectrum once you
have the CSV -- see `tools/spa_tool.py`/`jdx_tool.py` and
docs/nulabreport-manual.tex \S4.6 and its Tools section:]_

<!-- ```{=latex}
\irspectrum
  [ymin=40]
  {ir/plain/product_plain.csv}
  {Transmittance \%}
  {<peaklist from spa_tool.py/spa_peaks.py>}
  {Crude product IR spectrum.}
``` -->

# Conclusion

_[Placeholder: one or two sentences on whether the aim was achieved.]_

# References

::: {#refs}
:::

<!-- ============================================================
     BUILD NOTES
     
     Compiled with nulabreport v1.24.0, pdfmd v3.15.1 -- 2026-09-30 17:29:02

     Compile History:
       - Compiled with nulabreport v1.23.0, pdfmd v3.15.1 -- 2026-09-30 16:54:59
       - Compiled with nulabreport v1.22.0, pdfmd v3.15.1 -- 2026-09-30 16:40:57
       - Compiled with nulabreport v1.22.0, pdfmd v3.11.2 -- 2026-09-28 17:31:23
     ============================================================ -->
