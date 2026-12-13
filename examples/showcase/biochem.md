---
title: "Lab 3 --- Protein Concentration by the Bradford Assay"
author: "A. Student"
studentid: "202600000"
performed: "29 September 2026"
pdfmd-options: {kit: 'nulabreport:biochem'}
---

# Introduction

_Showcase report. The prose and the numbers are placeholders that show what the
biochem style does._

The Bradford assay estimates protein concentration from the shift in absorbance of a
dye that binds the protein. Absorbance is proportional to concentration over a limited
range, which is the Beer–Lambert law [@harris2010].

## Purpose

To prepare a calibration curve with bovine serum albumin (BSA) standards and use it to
find the concentration of an unknown protein sample.

# Methodology

Six BSA standards from 0 to 1.0 mg/mL were mixed with the dye reagent. After five
minutes the absorbance of each was read at 595 nm against the blank.

# Observations and results

## Observations for each step

The reagent turned from brown to blue within a minute in the tubes with more protein.

## Calibration curve

The absorbance of the standards is in \cref{tbl:std} and the fitted line is in
\cref{fig:bradford}.

| Standard | BSA / mg/mL | $A_{595}$ |
|:---------|------------:|----------:|
| S0       | 0.0         | 0.052     |
| S1       | 0.2         | 0.181     |
| S2       | 0.4         | 0.309     |
| S3       | 0.6         | 0.425     |
| S4       | 0.8         | 0.571     |
| S5       | 1.0         | 0.682     |

: Absorbance of the BSA standards (illustrative data) {#tbl:std}

```{=latex}
\irspeccalibration[height=2.6in,slope=0.6337,intercept=0.0531,r2=0.9992,xlabel={BSA (mg/mL)},ylabel={Absorbance (595 nm)}][H]{data/bio_points.csv}{Bradford calibration line for the BSA standards (illustrative data).\label{fig:bradford}}
```

The unknown gave $A_{595} = 0.364$, so its concentration is
$(0.364 - 0.0531)/0.6337 = 0.49$ mg/mL.

## Purity of the sample

The same samples were run on an SDS-PAGE gel to check that the unknown contained one
main protein (\cref{fig:gel}). The ladder in lane 1 gives the masses of the bands.

```{=latex}
\gelfigure[width=0.38\linewidth]{data/gel/gel.png}{SDS-PAGE of the standards and the unknown. Lane 1, prestained ladder; lanes 2, 4 and 5, protein samples (synthetic gel, not real data).\label{fig:gel}}
```

# Difficulties and challenges

The dye precipitated slightly in the most concentrated standard, which may have
lowered its absorbance.

# Discussion

The line is linear over the range used ($R^2 = 0.9992$). The unknown lies inside the
range of the standards, so the value comes from interpolation and not extrapolation.

# Conclusion

The unknown protein sample has a concentration of about 0.49 mg/mL (illustrative).

# References

::: {#refs}
:::
