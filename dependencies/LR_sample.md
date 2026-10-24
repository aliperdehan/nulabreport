---
title: "Dehydration of Methylcyclohexanols"
author: "Student Name"
date: "01.09.2026"
experiment: 9
group: 1
---

# Introduction

## Theory

It is a tendency of natural systems to pursue equilibria, and the acid-catalysed
dehydration of an alcohol is a clear instance of one that must be deliberately
displaced from equilibrium to be of any preparative use. An alcohol is converted
into an alkene by the elimination of a molecule of \ce{H2O} across two adjacent
carbons, a transformation catalysed by strong acids and intrinsically reversible
(Reaction \ref{rxn:e1}) [@palleros2000].

\begin{reaction}\label{rxn:e1}
  \chemfig{R-CH(-[3]OH)-CH_2-R'} ->[\ce{H+}, \Delta] \chemfig{R-CH=CH-R'} + \ce{H2O}
\end{reaction}

The equilibrium constant for this dehydration can be written generally as shown
in Formula \ref{eq:keq}.

\begin{equation}\label{eq:keq}
  K_{eq} = \frac{[\text{alkene}][\ce{H2O}]}{[\text{alcohol}]}
\end{equation}

The reactivity order of carbocation intermediates (3\textdegree\ > 2\textdegree\ >
1\textdegree) follows directly from hyperconjugative stabilisation \prelab{9}.
Where the medium is strongly acidic, \pH\ values well below 7 are typical, and
the \pKa\ of the protonated alcohol is approximately $-2$, which explains why
protonation is fast and reversible.

## Purpose

To dehydrate methylcyclohexanols under acid catalysis and to characterise the
product by infrared spectroscopy \inlab{1}.

## Techniques

- **Microscale acid-catalysed dehydration:** the core synthetic technique.
- **Infrared spectroscopy:** confirms loss of the alcohol O--H and appearance of
  alkene character.

## Procedure

750 \si{\micro\liter} of 1-methylcyclohexanol and 225 \si{\micro\liter} of
85\% \ce{H3PO4} were combined in a 3 mL conical vial with a boiling chip.

# Materials

### Glassware

3 mL conical vial, Hickman still head, air condenser.

### Equipment

Adjustable 100--1000 \si{\micro\liter} micropipette, hot plate, IR spectrometer.

# Chemicals

The properties of all reagents used in the laboratory work are summarised in
Table 1 [@palleros2000; @pubchem-methylcyclohexanol].

\chemicals{methylcyclohexanol-1, phosphoric-acid, methylcyclohexene-1}{Properties of the chemicals used}

# Calculations

A worked example for the theoretical yield is as follows. With
$n_{\text{alcohol}} = \SI{9.13}{\milli\mole}$ and $M_{\text{alkene}} =
\SI{96.17}{\gram\per\mole}$, Formula \ref{eq:mtheor} gives the theoretical mass.

\begin{equation}\label{eq:mtheor}
  m_{\text{theor.}} = n \times M = 9.13 \times 96.17 \approx \SI{878}{\milli\gram}
\end{equation}

The masses recorded on the day, and the yield they give, are collected in
\cref{tbl:masses}.
Nothing in prose refers to these arithmetic steps, so they are set without
numbers:

$$1.412 - (0.318 + 0.094) = \SI{1.000}{\gram}$$

| Quantity                        | Value |
|:--------------------------------|------:|
| Mass of the empty vial, g       | 0.318 |
| Mass of the boiling chip, g     | 0.094 |
| Mass of vial and product, g     | 1.412 |
| Mass of the product, g          | 1.000 |
| Theoretical yield, g            | 0.878 |
| Percentage yield, \%            | 114   |

: Masses recorded and the yield calculated from them {#tbl:masses}

# Discussion

This laboratory work was conducted to dehydrate 1-methylcyclohexanol under acid
catalysis and to characterise the resulting alkene. It can be reported that the
aim of the work was fully achieved, as the infrared spectrum showed loss of the
\ce{O-H} stretch near \SI{3300}{\per\centi\meter} and the emergence of a
\ce{C=C} out-of-plane band at \SI{795}{\per\centi\meter}.

The stock acid was \SI{0.152}{\molar} and the still head was open to the
atmosphere at \SI{1.0}{\atm}; across the three runs the mean recovered mass was
$\xoverline{m} = \SI{0.94}{\gram}$.

A percentage yield above 100\% is not physically possible and indicates that the
collected distillate still contained water carried over from the reaction
mixture, so the mass figure above should be read as an upper bound rather than a
yield.

The full-width gas-chromatography trace below is reproduced in landscape to keep
every retention-time label legible.

\begin{landscape}
\begin{figure}[H]
  \centering
  \fbox{\parbox[c][0.86\textheight][c]{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{\centering
  (placeholder — replace this box with
  \texttt{\textbackslash includegraphics[width=\textbackslash linewidth]\{gc-trace.pdf\}})}}
  \caption{Original chromatogram, full retention-time axis}
\end{figure}
\end{landscape}

# Conclusion

In this laboratory work, 1-methylcyclohexanol was dehydrated under acid
catalysis and the product characterised by infrared spectroscopy. The aim of the
lab was fully achieved.

# References

::: {#refs}
:::
