# digitize-demo -- `irspec digitize convert --palleros` / `--omnic`, end to end

Real inputs (not synthetic): two Palleros figures (`img/Palleros_Fig*.png`, the
clean black-on-white output of `tools/palleros_figs.py`) and two full-screen
OMNIC screenshots (`img/omnic_*.png`, lossless conversions of the instructor's
`.bmp` files in `LR1-2/ir/authentic-instructor/`).

```
bash make.sh                      # img/ -> csv/ plain/ check/ (+ logs, overlays)
latexmk -lualatex digitize-demo.tex   # or: bash ../../build.sh digitize-demo
```

Each case prints calibration, a redraw check and a peak check against the band
positions printed on the image (typed in `make.sh`); `check/*.log` keeps them.
The PDF shows, per case: original, traced curve on it (red; blue on OMNIC,
whose own line is red), an enlarged detail, and the `\irspectrum` plot of the
plain CSV with the printed bands as labels.

What to look for: Fig. 21.2 changes x scale 2:1 at 2000 cm-1 and is tilted
0.18 deg (levelled); phenacetin's trace runs past its last major tick. Palleros
y values are the plot's own scale, not 0-100.

Note: `img/Palleros_Fig21-2_...png` is the LR4-5 figure with its 360 dpi
metadata removed (pixels unchanged). With the dpi tag, LaTeX's `trim=` (in bp)
for the enlarged detail lands outside the image and the left panel comes out blank.
