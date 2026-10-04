---
title: "Markdown authoring conventions --- demo"
author: "Student Name"
date: '\today'
experiment: 0
group: 0
---

# Introduction

This document exercises the real markdown-authoring path (built with
`pdfmd`, going through `nulabreport.lua`), as opposed to the standalone
`.tex` demos in this folder, which compile directly and never touch pandoc
at all. It demonstrates the two things that only show up at this layer: an
ordinary markdown table rendered in house style, and both real conventions
for embedding raw LaTeX that a bare macro call in markdown would otherwise
truncate (see `nulabreport-manual.tex`'s "Raw LaTeX in markdown" section).

## Materials

An ordinary markdown table, rendered booktabs by `nulabreport.lua`'s
`Table()` (orgchem's default house style):

| Spot              | $R_f$ |
|:-------------------|------:|
| Starting material  |  0.42 |
| Product            |  0.72 |

: Retention factors measured [@palleros2000]

## Chemicals

`\chemicals{...}` is a multi-argument raw macro call, so it must be wrapped
in a `{=latex}` fence -- a bare call here would be silently truncated at its
first mandatory brace group:

```{=latex}
\chemicals{acetanilide, water}{Properties of the chemicals used}
```

Physical and hazard data for the chemicals used are drawn from the PubChem
compound records [@pubchem].

## Mechanism

The other real convention for raw LaTeX: keep it in its own file under
`tex/` and pull it in with a single, trivially-safe `\input` --- the real
CHEM212L LR1-2 convention, used for every scheme/figure/table in that
report:

```{=latex}
\input{tex/scheme-demo.tex}
```

# References

::: {#refs}
:::

<!-- ============================================================
     BUILD NOTES

     Compiled with nulabreport v1.25.1, pdfmd v3.15.1 -- 2026-10-04 19:00:16
     ============================================================ -->
