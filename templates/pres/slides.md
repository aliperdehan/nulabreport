---
title: "[Title of the talk]"
subtitle: "[Subtitle, or delete this line]"
author: "[Your name]"
date: "[Date]"
course: "[CHEM 212 Lab]"
instructor: "[Instructor]"
pdfmd-options: {kit: nulabreport:pres}
# slidelogo: full              # full | shield | none
# slidelogopos: bottom-left    # bottom-left | top-left | top-right | bottom-right
---

<!-- A 16:9 deck in the house style: `pdfmd slides.md`. One `#` heading per slide. A `::: source` block puts its
     text in the slide's bottom row (two lines fit); a table becomes a booktabs table shrunk to the slide when it is
     wider; \labfit{...} does the same for a scheme. The manual's section "Slides (pres mode)" has the rest. -->

# [A content slide]

- [A point, about one line]
- [Another point, with a citation] [@palleros2000]
- [Quantities and formulae: \qty{1.51}{\gram} of \ce{NaBH4}]

::: source
[Author, A. et al. *Journal* **Year**, *Volume*, Pages.]
:::

# [A scheme beside a list]

:::::: columns
::: column
- [Step one]
- [Step two]
:::
::: column
```{=latex}
\begin{center}
\labfit{\chemfig{*6(=-=(-OH)-=-)}}
\end{center}
```
:::
::::::

# [A table]

Table: [Caption, or delete this line]

| [Column] | [Column] | [Number] |
|:---------|:---------|---------:|
| [a]      | [b]      |      1.0 |
| [c]      | [d]      |      2.0 |

# [Compound hazards]

```{=latex}
\prelabhazards{ethanol, hydrochloric-acid}{[Flammability and hazards of the compounds used]}
```

# References

::: {#refs}
:::
