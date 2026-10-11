# spectra-demo -- `spectrum_digitize.py ms` / `nmr`, end to end

Real inputs (not synthetic): four Palleros figures in `img/`, the clean
black-on-white output of `tools/palleros_figs.py` (copies of the ones in the
CHEM212L reports: MS Fig. 22.12a; 13C Figs. 22.5, 21.10, 21.7).

```
bash make.sh                          # img/ -> csv/ check/ (logs, overlays, peak lists)
latexmk -lualatex spectra-demo.tex    # or: bash ../../build.sh spectra-demo
```

`make.sh` holds every argument: the first major tick and the step of each
ruler (`--x-ticks 200:-20`), typed from the figure, never read by OCR; the
solvent; and `--check`, the shifts read or printed elsewhere. `check/*.log`
keeps each run's calibration, trace and peak checks; `check/*.list` is the
peak list (line 1, the `\labplot` options it needs), pasted into
`spectra-demo.tex` by hand, as a report would.

What to look for:
- Fig. 22.12a: 121 ticks one m/z apart; the sticks stand on whole m/z.
- Fig. 22.5: the two label styles, `follow` (default) and `top`, and the
  solvent arrow.
- Fig. 21.10: an expansion inset is calibrated on its own ruler and drawn as
  a second plot, with its own CSV and peak list (`*_inset1.*`).
- Fig. 21.7: the solvent mark moves aside for the 76.5 label; two lines run
  off the top of the figure (`*` in the log), read just below the cut.
