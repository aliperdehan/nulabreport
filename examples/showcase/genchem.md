---
title: "Acidity of Vinegar by Titration"
author: "A. Student"
date: "01.09.2026"
experiment: 3
group: 2
pdfmd-options: {kit: 'nulabreport:genchem'}
---

# Introduction

_Showcase report. The prose and the numbers are placeholders that show what the
genchem style does: ruled grid tables with the caption below._

Commercial vinegar is a dilute solution of acetic acid. Its concentration can be
found by titration with a standard base, as in \cref{eq:titration}.

\begin{equation}\label{eq:titration}
  \ce{CH3COOH + NaOH -> CH3COONa + H2O}
\end{equation}

# Materials

### Glassware

Burette, pipette, 125 mL Erlenmeyer flasks.

### Equipment

Retort stand and clamp.

### Consumables

Wash bottle, indicator dropper.

# Chemicals

Data for the chemicals used are summarised in \cref{tbl:chemicals} [@pubchem].

```{=latex}
\chemicals{acetic-acid, sodium-hydroxide[0.1000~M], phenolphthalein, water}
  {\label{tbl:chemicals}Properties of the chemicals used}
```

# Procedure

Vinegar was diluted tenfold. A 10.00 mL sample of the dilution was pipetted into a
flask, mixed with 25 mL of water and titrated with 0.1000 M sodium hydroxide until
the first lasting pink colour.

# Data and Results

| Trial | Initial / mL | Final / mL | Volume / mL |
|:-----:|-------------:|-----------:|------------:|
| 1     | 0.40         | 16.35      | 15.95       |
| 2     | 16.35        | 32.20      | 15.85       |

: Burette readings for the titration of 10.00 mL of diluted vinegar (illustrative data)

The mean volume of 15.90 mL gives $15.90 \times 10^{-3}\,\text{L} \times 0.1000\,\text{M} = 1.590\,\text{mmol}$
of acetic acid in 10.00 mL, so the diluted sample is 0.159 M and the vinegar is
1.59 M, or 9.5 % w/v.

# Discussion

The value is higher than the 5 % w/v printed on typical labels, because the numbers
here are illustrative. A real source of error is the endpoint colour, which depends
on how quickly the base is added near the end.

# Conclusion

The vinegar sample contains $1.59$ M acetic acid (illustrative).

# References

::: {#refs}
:::
