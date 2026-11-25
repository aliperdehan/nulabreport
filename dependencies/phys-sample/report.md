---
title: "Horizontal Projectile Motion"
experiment: 3
course: PHYS 161
section: 1PLb
author:
  - Student One
  - Student Two
instructor: Instructor One
performed: '2026-10-13'
date: '20.10.2026'
bibliography: references.bib
pdfmd-options: {kit: "nulabreport:phys"}
---

<!-- Synthetic fixture. All measurements, people and references are invented. -->

# Objectives

Estimate the horizontal launch speed of a projectile and propagate the
measurement uncertainties to the result.

# Experimental Data

A ball rolls off a level bench onto a sheet of paper. The bench height is
$h = (0.800 \pm 0.005)\,\mathrm{m}$. The metre stick reads the horizontal
range with an uncertainty of $0.002\,\mathrm{m}$.

# Data Analysis

## Theory

For a horizontal launch, the time of flight is $t=\sqrt{2h/g}$ and the
speed is $v=R/t$. The synthetic lab notes introduce the model [@motion].

## Error propagation

With independent uncertainties in height and range, the synthetic
measurement guide [@uncertainty] gives the quadrature rule.

```{=latex}
\begin{equation}
u_v = v\sqrt{\left(\frac{u_R}{R}\right)^2
                  + \left(\frac{u_h}{2h}\right)^2}.
\label{eq:propagation}
\end{equation}
```

Equation \eqref{eq:propagation} gives an instrument contribution of around
$0.008\,\mathrm{m\,s^{-1}}$ at the average range.

| Trial | Range (m) |
|:------|----------:|
| 1     |     0.812 |
| 2     |     0.803 |
| 3     |     0.809 |
| Average |   0.808 |
| CV (%)  |    0.57 |

Table: Synthetic horizontal ranges.

![Measured range by trial.](range.png){width=60%}

# Discussion

The trial-to-trial spread reflects random variation in the release. A bench
that slopes downward changes the launch angle systematically. Check the bench
with a spirit level and use a fixed release gate in a repeat run.

# Conclusion

The average range gives a launch speed of $2.00\,\mathrm{m\,s^{-1}}$.
The model and uncertainty calculation address the two objectives.

# References

::: {#refs}
:::

# Contribution

Student One set up the synthetic data. Student Two performed the calculations.

# Appendix

Raw ranges in metres, in run order: 0.812, 0.803, 0.809.
