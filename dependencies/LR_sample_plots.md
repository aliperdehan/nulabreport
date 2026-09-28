---
title: "Smoke-test fixture: plots and side-by-side layout"
author: "Student Name"
date: "01.09.2026"
experiment: 9
group: 1
---

# Introduction

Fixture document for `dependencies/smoke-test.sh`'s "v1.5+ features" section
-- exercises every macro added since the original `LR_sample.md` was
written, so a regression in any of them fails the smoke test instead of
being caught only by eye. Not meant to read as a real report.

# Chemicals

\begin{sidefigure}{r}{auto}
\chemfig{**6(---(-(=[3]O)-[-1]O^{-}K^{+})-(-(=[5]O)-[1]OH)--)}
\caption{KHP.\label{fig:khp-smoke}}
\end{sidefigure}
Sidefigure with \texttt{width=auto} around a chemfig structure, text flowing
beside it -- this paragraph exists only to give the wrap something to flow
around.

# Spectra

```{=latex}
\irspectrum
  [ymin=40]
  {resgent_plain.csv}
  {Transmittance \%}
  {3320.8/76.5,1650.8/63.35,1224.6/52.51}
  {Single IR spectrum.}
```

```{=latex}
\irspectrumcompare
  {resgent_plain.csv}
  {ch1_plain.csv}
  {ylabel={Transmittance \%}, ymin=40}
  {ylabel={Transmittance \%}, ymin=32}
  {3320.8/76.5,1650.8/63.35}
  {3279.4/75.47,1656.6/51.9}
  {Reagent vs.\ product, independent y-scales.}
```

```{=latex}
\irspectrumstack
  {\irpanel{resgent_plain.csv}{ylabel={Transmittance \%}, ymin=40}{3320.8/76.5}
   \irpanel{ch1_plain.csv}{ylabel={Transmittance \%}, ymin=32}{3279.4/75.47}}
  {Two-panel IR stack.}
```

```{=latex}
\irspectrumpage
  {\irpanel{resgent_plain.csv}{ylabel={Transmittance \%}, ymin=40}{3320.8/76.5}
   \irpanel{ch1_plain.csv}{ylabel={Transmittance \%}, ymin=32}{3279.4/75.47}}
  {IR stack given its own page.}
```

# Chromatograms

```{=latex}
\chromatogram
  [ylabel={FID signal / counts}, ymax=1190000]
  {gc_group1_plain.csv}
  {2.84/585842/731681/{Methanol},3.02/594422/617818/{Ethanol}}
  {Single chromatogram.}
```

```{=latex}
\chromatogramstack
  {\chrompanel{gc_group1_plain.csv}{ylabel={Group 1}, ymax=1090000}
     {2.84/585842/721292/{Methanol},3.02/594422/616047/{Ethanol}}
   \chrompanel{gc_group2_plain.csv}{ylabel={Group 2}, ymax=1170000}
     {2.86/571332/717440/{Methanol},3.05/582774/605728/{Ethanol}}}
  {Two-run chromatogram stack.}
```

# A built-in plot kind

```{=latex}
\labplot
  [kind=titration]
  {titration_demo.csv}
  {15.0/14.8/15.2/{Equivalence point}}
  {The built-in titration plot kind (v1.22.0), used directly.}
```

# References

::: {#refs}
:::
