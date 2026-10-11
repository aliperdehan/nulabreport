# spectra-demo -- `spectrum_digitize.py ms` / `nmr`, end to end

Real inputs (not synthetic): five Palleros figures in `img/`, the clean
black-on-white output of `tools/palleros_figs.py` (copies of the ones in the
CHEM212L reports: MS Fig. 22.12a; 13C Figs. 22.5, 21.10, 21.7; 1H Fig. 22.4).

```
bash make.sh                          # img/ -> csv/ check/ (logs, overlays, calls)
latexmk -lualatex spectra-demo.tex    # or: bash ../../build.sh spectra-demo
```

`make.sh` holds every argument: the first major tick and the step of each
ruler (`--x-ticks 200:-20`), typed from the figure, never read by OCR; the
solvent; `--check`, the shifts read or printed elsewhere; for 1H `--mhz` and
`--protons`. Each NMR run writes its whole `\labplot` call to `check/NAME.tex`
(`--tex-out`), which `spectra-demo.tex` `\input`s -- the way a report uses it.
Only the MS peak list (`check/MS_*.list`) is pasted. `check/*.log` keeps each
run's calibration, trace, integral and peak checks.

What to look for:
- Fig. 22.12a: 121 ticks one m/z apart; the sticks stand on whole m/z.
- Fig. 22.5: the two label styles, `follow` (default) and `top`, and the
  solvent arrow.
- Fig. 21.10: the expansion drawn inside the plot where the book has it (the
  default), then the same with `--inset-layout separate`; the 63.5 label has
  no room under the inset and goes beside its line.
- Fig. 21.7: the solvent mark moves aside for the 76.5 label; two lines run
  off the top of the figure (`*` in the log), read just below the cut.
- Fig. 22.4 (1H): two insets in place, five integral curves measured and
  taken out of the trace, labels with their integrals, and the multiplet
  table (`csv/H1_METHYL_CINNAMATE_mult.csv`) against LR6's hand read-out.
  Its CHCl3 line (7.27) is left unmarked, as the book leaves it
  (`--solvent-style none`; the book marks some solvent lines and not others).
