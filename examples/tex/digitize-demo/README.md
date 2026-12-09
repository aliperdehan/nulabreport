# digitize-demo -- `irspec digitize convert --palleros` / `--omnic`, end to end

Synthetic inputs: nothing here is measured or copied. `make-images.py` draws the four
pictures in `img/` (`synthetic_*.png`) from made-up bands and seeded noise, so the demo can
be shared freely and rebuilt to the same pixels. The curves carry a real scan's
imperfections (drift, a wandering baseline, fringes, the CO2 blip, vapour jitter). Two imitate a printed IR plot (clean
black-on-white, what `--palleros` reads); two imitate a full-screen spectrometer window
(grey axes, red curve, what `--omnic` reads, with no vendor icons or branding).

```
bash make.sh                      # make-images.py, then img/ -> csv/ plain/ check/
latexmk -lualatex digitize-demo.tex   # or: bash ../../build.sh digitize-demo
```

Each case prints calibration, a redraw check and a peak check against the band
positions printed on the image (typed in `make.sh`); `check/*.log` keeps them.
The PDF shows, per case: original, traced curve on it (red; blue on the windows,
whose own line is red), an enlarged detail, and the `\irspectrum` plot of the
plain CSV with the printed bands as labels.

What to look for: the ketone plot changes x scale 2:1 at 2000 cm-1 and is tilted
0.18 deg (levelled); tesseract misreads a tick label or two in the windows and the tool
reports and ignores them. The printed-style y values are the plot's own scale, not 0-100.
