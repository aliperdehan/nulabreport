# spectra-demo -- `irspec spectrum ms` / `nmr`, end to end

Synthetic inputs: nothing here is measured or copied. `make-images.py` draws the five
pictures in `img/` (`synthetic_*.png`) from made-up lines and seeded noise, in the clean
black-on-white layout of a printed figure (a mass spectrum, three 13C spectra, one 1H
spectrum), so the demo can be shared freely and rebuilt to the same pixels.

```
bash make.sh                          # make-images.py, then img/ -> csv/ check/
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
- the mass spectrum: 120 ticks one m/z apart; the sticks stand on whole m/z.
- the first 13C figure: the two label styles, `follow` (default) and `top`, and the
  solvent arrow.
- the alcohol: the expansion drawn inside the plot where a printed figure has it (the
  default), then the same with `--inset-layout separate`; the 63.4 label has no room
  under the inset and goes beside its line.
- the diaryl carbinol: the solvent mark moves aside for the 76.3 label; two lines run
  off the top of the figure (`*` in the log), read just below the cut.
- the 1H figure: two insets in place, five integral curves measured and taken out of
  the trace, labels with their integrals, and the multiplet table
  (`csv/H1_ESTER_mult.csv`) against what the picture was drawn with. Its CHCl3 line
  (7.27) is left unmarked (`--solvent-style none`; a printed figure may mark some
  solvent lines and not others).
