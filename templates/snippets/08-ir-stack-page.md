<!-- MANY SPECTRA ON A PAGE OF THEIR OWN (an appendix of peers' spectra, in-process
     checks). One \irpanel per spectrum: {csv}{panel options}{peaks}. The page is
     shipped on its own where it fits; [previous] as the first optional argument
     ships it before the call site instead. Must be in a {=latex} fence. -->
```{=latex}
\irspectrumpage
  {\irpanel{ir/plain/reagent_plain.csv}{ylabel={Transmittance \%}, ymin=40}
     {3320.8/76.5,1650.8/63.35,1224.6/52.51}
   \irpanel{ir/plain/product_plain.csv}{ylabel={Transmittance \%}, ymin=32}
     {3279.4/75.47,1656.6/51.9,1241.9/47.28}}
  {Reagent and crude product, full spectra, given their own page.}
```
