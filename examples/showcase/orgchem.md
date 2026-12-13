---
title: |
  Lab 4: Reduction of trans-Cinnamaldehyde with Sodium Borohydride
date: "15.09.2026"
experiment: 4
course: "Organic Chemistry II"
section: "1 ChemLab"
performed: "15 September 2026"
author:
  - 'A. Student \role{reporting, conducting}'
  - 'B. Student \role{conducting}'
instructor: "O. Instructor"
pdfmd-options: {kit: 'nulabreport:orgchem'}
---

# Introduction

_Showcase report. The prose and the numbers are placeholders, written to show what
the orgchem style does. The two IR spectra are the author's own._

The aim of this experiment was to reduce the aldehyde group of *trans*-cinnamaldehyde
to a primary alcohol without touching the conjugated C=C bond, and to confirm the
change by infrared spectroscopy [@palleros2000].

## Theory

Sodium borohydride delivers hydride to the carbonyl carbon. The resulting alkoxide
is protonated by the solvent. The overall change is shown in \cref{rxn:main}.

```{=latex}
\begin{reaction}\label{rxn:main}
  \chemfig{O=[:30]-[:-30]=[:30]-[:-30]*6(=-=-=-)} ->[\ce{NaBH4}][\ce{EtOH}] \chemfig{HO-[:30]-[:-30]=[:30]-[:-30]*6(=-=-=-)}
\end{reaction}
```

The theoretical yield follows from the limiting reagent, as in \cref{eq:yield}.

\begin{equation}\label{eq:yield}
  \text{yield} = \frac{m_{\text{isolated}}}{n_{\text{limiting}} \, M_{\text{product}}} \times 100\,\%
\end{equation}

# Materials

### Glassware

50 mL round-bottom flask, magnetic stir bar, 10 mL graduated cylinder, separatory funnel.

### Equipment

Analytical balance, magnetic stirrer, rotary evaporator, ATR-FTIR spectrometer.

### Consumables

TLC plates, Pasteur pipettes, filter paper.

# Chemicals

Physical and hazard data for the chemicals used are summarised in
\cref{tbl:chem-physical} and \cref{tbl:chem-hazards} [@pubchem].

```{=latex}
\prelabphysical{cinnamaldehyde, sodium-borohydride, ethanol, cinnamyl-alcohol, hydrochloric-acid}%
{Physical properties of the chemicals used\label{tbl:chem-physical}}

\prelabhazards{cinnamaldehyde, sodium-borohydride, ethanol, cinnamyl-alcohol, hydrochloric-acid}%
{Safety, flammability and toxicity of the chemicals used\label{tbl:chem-hazards}}
```

# Procedure

*trans*-Cinnamaldehyde (1.00 g) was dissolved in 10 mL of ethanol and the flask was
cooled in an ice bath. Sodium borohydride was added in small portions over five
minutes. After 20 minutes the reaction was quenched with 1 M hydrochloric acid and
the product was extracted into diethyl ether, dried and concentrated.

# Calculations

The masses recorded are in \cref{tbl:masses}. All values are illustrative.

| Quantity                          | Value |
|:----------------------------------|------:|
| Mass of cinnamaldehyde, g         | 1.00  |
| Amount of cinnamaldehyde, mmol    | 7.57  |
| Mass of cinnamyl alcohol isolated, g | 0.82 |
| Theoretical mass, g               | 1.02  |

: Masses recorded and the yield calculated from them {#tbl:masses}

Substituting into \cref{eq:yield} gives a yield of $0.82 / 1.02 \times 100\,\% = 80\,\%$.

# Results and Discussion

The IR spectra of the reagent and the isolated product are compared in
\cref{fig:ir}. The aldehyde C=O stretch at 1668 cm$^{-1}$ and the aldehyde C–H
doublet near 2741 and 2813 cm$^{-1}$ are absent from the product. A broad O–H band
appears at 3308 cm$^{-1}$ and a C–O stretch at 1069 cm$^{-1}$. The band at
about 965 cm$^{-1}$ in both spectra shows that the *trans* double bond survived.

The assignments are collected in \cref{tbl:ir}.

| Band, cm$^{-1}$ | Aldehyde | Alcohol | Assignment                          |
|:----------------|:--------:|:-------:|:------------------------------------|
| 3308            | absent   | present | O–H stretch                         |
| 2813, 2741      | present  | absent  | aldehyde C–H (Fermi doublet)        |
| 1668            | present  | absent  | C=O stretch, conjugated             |
| 1069            | absent   | present | C–O stretch of a primary alcohol    |
| 965             | present  | present | =C–H out of plane, *trans* alkene   |

: Infrared bands of the reagent and the product {#tbl:ir}

```{=latex}
\irspectrumcompare
  [height=2.6in]
  {ir/plain/aldehyde_plain.csv}
  {ir/plain/alcohol_plain.csv}
  {ylabel={Transmittance \%}, ymin=5}
  {ylabel={Transmittance \%}, ymin=15}
  {3027.7/90.7,2812.7/88.2,2741.3/89.0,1668.1/18.6,970.0/40.6}
  {3308.3/83.5,2860.9/87.2,1069.3/69.4,964.2/38.6}
  {ATR-IR spectra of \textit{trans}-cinnamaldehyde (top) and the isolated cinnamyl alcohol (bottom).\label{fig:ir}}
```

# Conclusion

Sodium borohydride reduced the aldehyde selectively. The IR evidence supports the
alcohol, and the yield of 80 % (illustrative) is reasonable for a single extraction.

# Questions

1. Why is the quench done with acid?
2. Why does sodium borohydride leave the C=C bond alone?

# References

::: {#refs}
:::
