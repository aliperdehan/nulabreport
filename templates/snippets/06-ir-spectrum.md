<!-- ONE IR SPECTRUM (orgchem). The CSV is the plain two-column file tools/spa_tool.py
     (or jdx_tool.py) writes. Arguments: [pgfplots options] {csv} {y label}
     {peak list wavenumber/label_y,...} {caption}. The peak list comes from
     tools/spa_peaks.py, not from the eye. `[none]` as a second optional argument
     makes it non-floating. Must be in a {=latex} fence. -->
```{=latex}
\irspectrum
  [ymin=40]
  {ir/plain/product_plain.csv}
  {Transmittance \%}
  {3279.4/75.47,3253.3/62.29,2982.4/76.25,1656.6/51.9,1241.9/47.28,1045.2/49.44,825.4/39.45}
  {Crude product IR spectrum.}
```
