<!-- TWO SPECTRA, stacked (own y-scales) or overlaid (one axis, two colours).
     `\irspectrumcompare{top csv}{bottom csv}{top opts}{bottom opts}{top peaks}
     {bottom peaks}{caption}`. With the third optional argument [overlay] the same
     call draws both on ONE axis. \irspectrumoverlay takes \irpanel entries and
     any number of traces. -->
```{=latex}
\irspectrumcompare
  {ir/plain/reagent_plain.csv}
  {ir/plain/product_plain.csv}
  {ylabel={Transmittance \%}, ymin=40}
  {ylabel={Transmittance \%}, ymin=32}
  {3320.8/76.5,1650.8/63.35,1224.6/52.51,836.0/57.38}
  {3279.4/75.47,1656.6/51.9,1241.9/47.28,825.4/39.45}
  {Reagent (top) and crude product (bottom).}
```

```{=latex}
\irspectrumoverlay
  [ymin=25]
  {\irpanel{ir/plain/product_plain.csv}{ylabel={Transmittance \%}}
     {3279.4/75.47,1656.6/51.9,1241.9/47.28,825.4/39.45}
   \irpanel{ir/plain/reagent_plain.csv}{}
     {3320.8/62,1609.3/40}}
  {Product (black) over reagent (red), one axis.}
```
