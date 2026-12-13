---
title: "Reducing an Aldehyde with Sodium Borohydride"
subtitle: "A showcase deck in the house style"
author: "A. Student"
date: "15 September 2026"
course: "CHEM 212 Lab"
instructor: "O. Instructor"
pdfmd-options: {kit: 'nulabreport:pres'}
---

# Why this reaction

- Sodium borohydride reduces aldehydes and ketones and leaves C=C bonds alone [@palleros2000]
- The reaction runs at room temperature in ethanol
- Quantities: \qty{1.00}{\gram} of aldehyde and \qty{0.15}{\gram} of \ce{NaBH4}

::: source
Placeholder slide: the text and numbers are illustrative.
:::

# The transformation

:::::: columns
::: column
- Hydride attacks the carbonyl carbon
- The alkoxide is protonated by the solvent
- The conjugated alkene survives
:::
::: column
```{=latex}
\begin{center}
\labfit{\chemfig{O=[:30]-[:-30]=[:30]-[:-30]*6(=-=-=-)}}

\medskip
\labfit{\chemfig{HO-[:30]-[:-30]=[:30]-[:-30]*6(=-=-=-)}}
\end{center}
```
:::
::::::

# Results

Table: Masses recorded (illustrative data)

| Quantity            | Value |
|:--------------------|------:|
| Aldehyde, g         |  1.00 |
| Product, g          |  0.82 |
| Yield, %            |    80 |

# The infrared evidence

```{=latex}
\irspectrumcompare
  [height=1.5in][none]
  {ir/plain/aldehyde_plain.csv}
  {ir/plain/alcohol_plain.csv}
  {ylabel={T \%}, ymin=-25, ytick={0,25,50,75,100}}
  {ylabel={T \%}, ymin=15, ytick={25,50,75,100}}
  {1668.1/18.6,2741.3/89.0}
  {3308.3/83.5,1069.3/69.4}
  {Aldehyde (top) and alcohol (bottom): the C=O band is gone and an O--H band appears.}
```

# Compound hazards

```{=latex}
\prelabhazards{cinnamaldehyde, sodium-borohydride, ethanol}{Hazards of the compounds used}
```

# References

::: {#refs}
:::
