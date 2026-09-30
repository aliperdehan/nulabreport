---
title: "Experiment Title Goes Here"
author: "Student Name"
date: "01.09.2026"
experiment: 1
course: "Quantitative Chemical Analysis"
section: "1 ChemLab"
instructor: "O. Instructor"
performed: "1 September 2026"
unknown: 1
---

# Introduction

_[Placeholder: the analytical method (e.g. acid-base titration,
gravimetry), what it determines, and why it's suited to this analyte.]_

## Theory

_[Placeholder: the relevant equilibrium/stoichiometry, with a numbered
equation for anything referenced later:]_

\begin{equation}\label{eq:titr}
  n_{\text{analyte}} = M_{\text{titrant}} \times V_{\text{eq}}
\end{equation}

# Materials

### Glassware

_[List glassware used, e.g. burette, volumetric flask.]_

### Equipment

_[List equipment used, e.g. analytical balance, pH meter.]_

### Consumables

_[List consumables used, e.g. indicator solution.]_

# Chemicals

```{=latex}
\chemicals{khp, phenolphthalein, sodium-hydroxide[0.11487~M]}
  {\label{tbl:chemicals}Properties of the chemicals used}
```

# Results and Calculations

_[Placeholder: the raw titration data table, the worked calculation for one
trial (Equation \ref{eq:titr}), and the standard-deviation/RSD across
trials.]_

| Trial | Volume of titrant, mL | Result |
|:-----:|:----------------------:|:------:|
| 1     | _0.00_                  | _0.0000_ |
| 2     | _0.00_                  | _0.0000_ |
| 3     | _0.00_                  | _0.0000_ |

: Titration results

$$\bar{x} = \frac{\sum x_i}{n}, \qquad s = \sqrt{\frac{\sum (x_i - \bar{x})^2}{n-1}}$$

_[If you recorded pH vs.\ volume, plot it with the built-in `titration`
plot kind (v1.22.0, docs/nulabreport-manual.tex \S4.8) -- a CSV with
`volume`/`ph` columns, no `\labdefineplotkind` needed:]_

<!-- ```{=latex}
\labplot[kind=titration]{titration.csv}
  {<equivalence volume>/<pH there>/<label y>/{Equivalence point}}
  {Titration curve.}
``` -->

# Discussion

_[Placeholder: how the result compares to the accepted/expected value, the
sources of error, and whether they're random or systematic.]_

# Conclusion

_[Placeholder: the determined value with its uncertainty, and whether the
aim of the analysis was achieved.]_

# References

::: {#refs}
:::

<!-- ============================================================
     BUILD NOTES
     
     Compiled with nulabreport v1.24.0, pdfmd v3.15.1 -- 2026-09-30 17:29:36

     Compile History:
       - Compiled with nulabreport v1.22.0, pdfmd v3.15.1 -- 2026-09-30 16:41:20
       - Compiled with nulabreport v1.22.0, pdfmd v3.11.2 -- 2026-09-28 17:31:49
     ============================================================ -->
