<!-- TITRATION CURVE (qca). CSV with columns volume,ph. The peak-list argument
     is equivalence-volume / pH-there / label-y / {label}. The built-in
     `titration` plot kind; no \labdefineplotkind needed. Other data types: define
     a kind (manual, "Plot kinds"). -->
```{=latex}
\labplot
  [kind=titration]
  {titration/titration.csv}
  {15.0/14.8/15.2/{Equivalence point}}
  {Titration of the unknown with 0.1149 M NaOH.}
```
