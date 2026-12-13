---
title: "The Simple Pendulum"
experiment: "3"
course: PHYS 161
section: "2"
author:
  - Student One
  - Student Two
instructor: "O. Instructor"
performed: "10/10/2026"
date: "17/10/2026"
look: latex
bibliography: references.bib
pdfmd-options: {kit: "nulabreport:phys"}
---

# Objectives

_Showcase report. The prose and the numbers are placeholders that show what the phys
style does: IEEE references, a contribution section and the physics cover._

To measure the period of a simple pendulum for several lengths and obtain the
acceleration of free fall $g$ from the slope of $T^2$ against $L$.

# Experimental Data

The length of a string was measured with a ruler ($\pm 0.1$ cm) and the time of ten
oscillations with a stopwatch ($\pm 0.2$ s). The period is the time divided by ten.

| $L$ / m | $10T$ / s | $T$ / s | $T^2$ / s$^2$ |
|--------:|----------:|--------:|--------------:|
| 0.200   | 9.0       | 0.90    | 0.81          |
| 0.400   | 12.7      | 1.27    | 1.61          |
| 0.600   | 15.6      | 1.56    | 2.43          |
| 0.800   | 18.0      | 1.80    | 3.24          |
| 1.000   | 20.2      | 2.02    | 4.08          |

: Measured lengths and periods (illustrative data)

# Data Analysis

## Theory

For small angles the period is [@halliday2014]

\begin{equation}\label{eq:T}
  T = 2\pi\sqrt{\frac{L}{g}}
  \quad\Longrightarrow\quad
  T^2 = \frac{4\pi^2}{g}\,L .
\end{equation}

\Cref{fig:pendulum} shows the fit. The slope $a$ gives $g = 4\pi^2/a$.

```{=latex}
\irspeccalibration[slope=4.085,intercept=-0.017,r2=0.9999,equation=false,height=2.6in,xlabel={$L$ (m)},ylabel={$T^2$ (s$^2$)}][H]{data/phys_points.csv}{$T^2$ against $L$ with the least-squares line (illustrative data).\label{fig:pendulum}}
```

## Error propagation

With a relative uncertainty $\delta a / a = 1\,\%$ in the slope,
\begin{equation}
  \frac{\delta g}{g} = \frac{\delta a}{a}
  \quad\Rightarrow\quad
  g = (9.66 \pm 0.10)\ \text{m/s}^2 .
\end{equation}

# Discussion

The value is 1.5 % below the accepted $9.81$ m/s$^2$. The stopwatch reaction time is a
random error, averaged out by timing ten swings. A systematic error comes from
measuring $L$ to the knot and not to the centre of the bob.

# Conclusion

The objective was met: $g = 9.66 \pm 0.10$ m/s$^2$ (illustrative).

# References

::: {#refs}
:::

# Contribution

Student One built the setup and took the data. Student Two analysed the data and
drafted the report.
