---
title: "Standardisation of Sodium Hydroxide and a Spectrophotometric Calibration"
date: "22.09.2026"
experiment: 2
course: "Quantitative Chemical Analysis"
section: "1 ChemLab"
performed: "22 September 2026"
unknown: 5
author:
  - 'A. Student \role{reporting}'
  - 'B. Student'
instructor: "O. Instructor"
tablestyle: booktabs
pdfmd-options: {kit: 'nulabreport:qca'}
---

# Introduction

_Showcase report. The prose and the numbers are placeholders that show what the qca
style does in its fancy look: the black scheme and booktabs tables._

Sodium hydroxide absorbs carbon dioxide from the air, so its concentration is fixed
by titration against a primary standard, potassium hydrogen phthalate [@harris2010].
The concentration follows from \cref{eq:conc}.

\begin{equation}\label{eq:conc}
  c_{\text{NaOH}} = \frac{m_{\text{KHP}}}{M_{\text{KHP}} \, V_{\text{NaOH}}}
\end{equation}

# Materials

**Glassware:** 50 mL burette, 250 mL Erlenmeyer flasks, 100 mL volumetric flask.
**Equipment:** analytical balance, UV-Vis spectrophotometer.

# Chemicals

Physical and hazard data are in \cref{tbl:chem-physical} and \cref{tbl:chem-hazards} [@pubchem].

```{=latex}
\prelabphysical{khp, sodium-hydroxide[0.1000~M], phenolphthalein, water}%
{Physical properties of the chemicals used\label{tbl:chem-physical}}

\prelabhazards{khp, sodium-hydroxide[0.1000~M], phenolphthalein, water}%
{Safety, flammability and toxicity of the chemicals used\label{tbl:chem-hazards}}
```

# Procedure

Three portions of KHP of about 0.5 g were weighed, dissolved in water and titrated
to the first permanent pink colour of phenolphthalein.

# Calculations

The titrant volumes are in \cref{tbl:titration}.

| Trial | $m_{\text{KHP}}$ / g | $V_{\text{NaOH}}$ / mL | $c_{\text{NaOH}}$ / M |
|:-----:|---------------------:|-----------------------:|----------------------:|
| 1     | 0.5104               | 24.95                  | 0.1002                |
| 2     | 0.5121               | 25.05                  | 0.1001                |
| 3     | 0.5087               | 24.90                  | 0.1000                |

: Titration of KHP with sodium hydroxide (illustrative data) {#tbl:titration}

The mean is $\bar{x} = 0.1001$ M with a sample standard deviation
$s = \sqrt{\sum (x_i - \bar{x})^2 / (n-1)} = 0.0001$ M.

A second part of the experiment fitted a calibration line to six iron standards. The
fit and the concentration of the unknown are in \cref{fig:cal}.

```{=latex}
\irspeccalibration[height=2.8in,slope=0.100,intercept=0.0027,r2=0.9998,xlabel={Fe (mg/L)},ylabel={Absorbance (510 nm)},unknowns={data/qca_unknown.csv}][H]{data/qca_points.csv}{Calibration line for the iron standards and the prediction for the unknown (illustrative data).\label{fig:cal}}
```

# Discussion

The relative standard deviation of the titration is 0.1 %, which is within the
expected precision of a burette reading. The largest systematic error is probably
the endpoint overshoot.

# Conclusions

The sodium hydroxide solution is $0.1001 \pm 0.0001$ M and the unknown contains
$2.4$ mg/L of iron (illustrative).

# References

::: {#refs}
:::
