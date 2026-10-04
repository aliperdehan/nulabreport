<!-- GAS CHROMATOGRAM (orgchem). Peaks are retention/ y-top / label_y / {name};
     the numbers come from tools/gc_tool.py integrate, which also avoids label
     collisions. \chromatogramstack / \chromatogrampage take \chrompanel entries
     the way the IR stacks take \irpanel. -->
```{=latex}
\chromatogram
  [ylabel={FID signal / counts}, ymax=1190000]
  {gc/group1_plain.csv}
  {2.84/585842/731681/{Methanol},3.02/594422/617818/{Ethanol}}
  {Group 1 chromatogram.}
```
