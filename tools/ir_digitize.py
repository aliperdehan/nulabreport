#!/usr/bin/env python3
"""ir_digitize.py -- an IR spectrum published only as a picture -> the house CSVs.

    python3 ir_digitize.py convert IMAGE --name NAME --out csv/NAME.csv \\
        --plain-out plain/NAME.csv [--overlay check.png] [--check PEAKS]

Self-contained, like this folder's other tools: what a future session needs
to reproduce a conversion is in this docstring, not only in a report's notes
or in chat. If you learn something new about an image layout, the fix goes
here.

===============================================================================
1. WHAT THIS IS FOR
===============================================================================
Some reference spectra exist only as images. The first case (LR6 prelab,
2026-09-28): trans-cinnamic acid has no IR on the NIST WebBook, and the
spectra ChemicalBook serves (e.g. chemicalbook.com/SpectrumEN_140-10-3_IR*.htm)
are SDBS plot images (GIF or JPEG, 715 x 553 px). This script reads the trace
off the image and writes the same two CSVs jdx_tool.py writes for a .jdx,
using jdx_tool.py's own writers, so \\irspectrum, spa_peaks.py and ir_corr.py
read the result like any other reference spectrum:

    --out        archival CSV: ';NAME;' header, semicolons, decimal commas,
                 descending wavenumber, fractional Transmittance (0-1), full
                 range -- the shape a WebBook %T .jdx converts to.
    --plain-out  plain CSV: 'wavenumber,intensity', ascending, %T (x100),
                 clipped >= 650 cm-1 at write time (jdx_tool.CLIP_CM).

Check the sampling line of the plot header before using one. SDBS publishes
several spectra per compound: 'NUJOL MULL' ones carry the mull's own C-H
bands (about 2950-2850, 1460, 1377 cm-1; for cinnamic acid, IR2, the two
strongest bands in the plot are Nujol), 'KBR DISC' ones do not. For
comparing against this lab's diamond-ATR spectra, prefer KBr disc or a
neat/ATR spectrum. Neither is ATR: ATR band intensities grow towards low
wavenumber and bands can sit a few cm-1 lower.

===============================================================================
2. CALIBRATION
===============================================================================
--layout sdbs (default). Detected, never assumed, from the image itself:
  - the plot box: the two long horizontal frame lines that enclose the
    trace (the top one is 100 %T, the bottom one 0 %T) and the two long
    vertical lines between them.
  - the x-axis: SDBS IR plots run 4000 -> 400 cm-1 with a change of scale
    at 2000 (4000-2000 at half the scale of 2000-400). The long tick marks
    just below the bottom frame line are every 500 cm-1: 4000, 3500, 3000,
    2500, 2000, 1500, 1000, 500. The script requires exactly eight, checks
    that the first four intervals are equal and the last three are equal
    (to within 1 px), and maps x piecewise-linearly through them. Below
    500 the 2000-400 scale is extrapolated to the right frame line (400).
  - the y-axis: the left frame's tick marks at 100, 50 and 0; the 50 tick
    must sit midway (to within 1 px), which checks the frame read.
  If any check fails, the script stops and says which, rather than
  guessing. Use --layout manual then.

--layout manual, for any other plot: give the box and at least two
calibration points per axis, in image pixels (0,0 = top left):
    --box LEFT,TOP,RIGHT,BOTTOM --x PX=WN --x PX=WN ... --y PX=T --y PX=T
Several --x points make a piecewise-linear map (for a scale change like
SDBS's). T is in %T. Only %T plots are supported: an absorbance plot would
need its own y-direction and is refused rather than silently inverted.

Resolution is set by the image. On a 715 px SDBS plot one pixel is 7.6 cm-1
above 2000 and 3.8 cm-1 below it, and 0.31 %T. Two bands closer than about
10 cm-1 above 2000 (5 cm-1 below) merge into one trough; nothing can recover
that from the picture.

===============================================================================
3. TRACE EXTRACTION
===============================================================================
Dark pixels (grey < --threshold, default 128) inside the box, not on the
frame lines. Connected blobs smaller than --min-blob pixels (default 6) are
dropped: JPEG speckle, not trace. In each pixel column the trace is a
vertical run of pixels: the line drawn from the previous column's value to
the next one's. The script writes TWO points per column, at the column
centre -/+ 0.25 px: the end of the run nearest the previous column's value
first, then the other end. That keeps every trough and peak tip exactly (a
single mean or median per column would cut them) while wavenumber still
strictly decreases. If a column holds more than one run (a crossing blob),
the one continuing the previous column is taken. Runs thicker than the line
(estimated from the flattest columns) are trimmed by half the line width at
each end, so a 2-3 px pen does not bias tips outwards.

===============================================================================
4. VERIFICATION (printed every run; exit status 2 if a check fails)
===============================================================================
  a. Calibration residuals (sdbs layout): the tick-spacing checks above.
  b. Trace fidelity: the digitized curve is drawn back onto a blank image
     of the same size and compared with the extracted trace pixels. Recall
     = share of trace pixels within 1 px of the redrawn curve; precision =
     the reverse. Both must be >= 0.98. --overlay PATH saves the original
     with the redrawn curve in red, for looking at.
  c. Optional peak check: --check "3067:52,3027:47,..." (wavenumber:%T,
     e.g. typed from the peak table SDBS prints under the plot) or
     --check-file with one 'wn %T' pair per line. Each listed peak is
     matched to the nearest digitized trough within 1.5 px (in cm-1 at
     that point of the axis). Matched peaks report their error; peaks with
     no trough that close are reported as unresolved at this resolution
     (usually a shoulder or one of a close pair), not as failures.
     The table is not read automatically: tesseract misreads SDBS's small
     bitmap font (2966 -> 24966), and the glyphs are resampled (106
     distinct pixel shapes for ten digits on IR2), so template matching is
     not reliable either. Type it, or read it off the image.

Validated 2026-09-28 on both SDBS No. 1997 (trans-cinnamic acid) images,
against their printed peak tables (35 peaks each, typed by hand):

                         IR1, KBr disc (JPEG)   IR2, Nujol mull (GIF)
    calibration          ticks 66/66/66/66, 131/132/132 px; ratio 1.995;
                         right frame 401 cm-1 (400 expected) -- both
    redraw recall/prec.  1.0000 / 1.0000         1.0000 / 1.0000
    peaks matched        32/35                   32/35
    |dwn| median, max    1.3, 6.3 cm-1           1.2, 10.3 cm-1
    unresolved           2671 (merged w. 2683),  3056 (merged w. 3066),
                         2614, 987               2966, 1620

The largest position errors (6-10 cm-1) are all in the broad acid O-H
envelope, 2500-2700 cm-1, where the trough bottoms are flat over several
pixels at 7.6 cm-1/px; sharp bands agree to 0-3 cm-1.

SDBS's printed %T is NOT on its own plot's scale. On both images the
digitized troughs fit  plot %T = 1.035-1.046 x table %T + 0.1-0.9  with
~1 %T scatter (fitted on the peaks within 5 %T, which drops a few %T
digits that are ambiguous in the bitmap font: 5/6/8). The tool reproduces
the plot (redraw = 1.0000); expect the peak check's d%T to run about +2
on SDBS images for this reason, not as an error.

Needs numpy and Pillow only (both in the system python3 here).
"""
import argparse
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jdx_tool  # noqa: E402  (house CSV writers)

SDBS_TICKS = [4000, 3500, 3000, 2500, 2000, 1500, 1000, 500]


class CalibrationError(Exception):
    pass


# ---------------------------------------------------------------------------
# calibration
# ---------------------------------------------------------------------------
def _runs(idx):
    """Consecutive integer runs in a sorted index array -> [(start, end)]."""
    if len(idx) == 0:
        return []
    out, s, p = [], idx[0], idx[0]
    for v in idx[1:]:
        if v != p + 1:
            out.append((s, p))
            s = v
        p = v
    out.append((s, p))
    return out


def find_box(dark):
    """Plot box = the two long vertical frame lines, and the long horizontal
    lines they end on. SDBS draws other full-width rules (header and table
    boxes), so the box is the horizontal pair the verticals span."""
    h, w = dark.shape
    cols = [c for c in range(w) if dark[:, c].sum() > 0.4 * h]
    vruns = _runs(np.array(cols))
    if len(vruns) < 2:
        raise CalibrationError("could not find two vertical frame lines")
    left, right = vruns[0][1], vruns[-1][0]
    # the longest run of the left frame line; its ends overshoot the box
    # (the 4000 tick continues it below), so the box is the first and last
    # full horizontal line inside that run
    a, b = max(_runs(np.where(dark[:, left])[0]), key=lambda r: r[1] - r[0])
    full = [r for r in range(a, b + 1) if dark[r, left:right + 1].mean() > 0.9]
    if len(full) < 2:
        raise CalibrationError("no pair of full horizontal frame lines on the left frame")
    return left, full[0], right, full[-1]


def sdbs_calibration(dark, box):
    left, top, right, bottom = box
    report = []
    # x: long ticks, the columns dark for 4+ px right below the frame
    below = dark[bottom + 1:bottom + 6, :]
    ticks = [c for c in range(left, right + 1) if below[:4, c].all()]
    ticks = [int(a) for a, _ in _runs(np.array(ticks))]
    if len(ticks) != 8:
        raise CalibrationError(f"expected 8 long x ticks (4000..500 every 500), found {len(ticks)} at {ticks}")
    if abs(ticks[0] - left) > 1:
        raise CalibrationError(f"first long tick at {ticks[0]}, frame at {left}: not a 4000 cm-1 start")
    d = np.diff(ticks)
    hi, lo = d[:4], d[4:]
    report.append(f"x ticks px {ticks}; 4000-2000 steps {[int(v) for v in hi]}, "
                  f"2000-500 steps {[int(v) for v in lo]}")
    if np.ptp(hi) > 1 or np.ptp(lo) > 1:
        raise CalibrationError("uneven tick spacing inside one scale segment")
    ratio = lo.mean() / hi.mean()
    report.append(f"scale ratio below/above 2000: {ratio:.3f} (SDBS: 2)")
    if abs(ratio - 2) > 0.05:
        raise CalibrationError(f"scale ratio {ratio:.3f}, expected 2: not the SDBS x-axis")
    px = list(ticks) + [right]
    per_px = 500 / lo.mean()
    wn = SDBS_TICKS + [500 - (right - ticks[-1]) * per_px]
    report.append(f"right frame = {wn[-1]:.0f} cm-1 (extrapolated; SDBS: 400)")
    # y: ticks on the left frame at 100 / 50 / 0
    ylines = [r for r in range(top, bottom + 1) if dark[r, left - 4:left].all()]
    yl = [a for a, _ in _runs(np.array(ylines))]
    mid = (top + bottom) / 2
    if not yl or min(abs(r - mid) for r in yl) > 1:
        raise CalibrationError(f"no 50 %T tick near row {mid:.1f} (left ticks at {yl})")
    report.append(f"y: 100 %T row {top}, 0 %T row {bottom}, 50 %T tick within 1 px of midpoint")
    return (np.array(px, float), np.array(wn, float)), (np.array([top, bottom], float), np.array([100.0, 0.0])), report


def parse_pairs(items, what):
    pts = []
    for it in items or []:
        try:
            a, b = it.split("=")
            pts.append((float(a), float(b)))
        except ValueError:
            sys.exit(f"--{what} {it!r}: expected PX=VALUE")
    if len(pts) < 2:
        sys.exit(f"--layout manual needs at least two --{what} points")
    pts.sort()
    return np.array([p for p, _ in pts]), np.array([v for _, v in pts])


def interp_extrap(v, xp, fp):
    """Piecewise-linear through (xp, fp), extended linearly past both ends."""
    v = np.asarray(v, float)
    out = np.interp(v, xp, fp)
    lo, hi = v < xp[0], v > xp[-1]
    out[lo] = fp[0] + (v[lo] - xp[0]) * (fp[1] - fp[0]) / (xp[1] - xp[0])
    out[hi] = fp[-1] + (v[hi] - xp[-1]) * (fp[-1] - fp[-2]) / (xp[-1] - xp[-2])
    return out


# ---------------------------------------------------------------------------
# trace
# ---------------------------------------------------------------------------
def drop_small_blobs(mask, min_size):
    h, w = mask.shape
    seen = np.zeros_like(mask)
    keep = np.zeros_like(mask)
    for r0, c0 in zip(*np.nonzero(mask)):
        if seen[r0, c0]:
            continue
        comp, q = [], deque([(r0, c0)])
        seen[r0, c0] = True
        while q:
            r, c = q.popleft()
            comp.append((r, c))
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < h and 0 <= cc < w and mask[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        q.append((rr, cc))
        if len(comp) >= min_size:
            for r, c in comp:
                keep[r, c] = True
    return keep


def extract_trace(mask):
    """-> list of (col, row_entry, row_exit) in pixel coordinates."""
    h, w = mask.shape
    col_runs = {c: _runs(np.nonzero(mask[:, c])[0]) for c in range(w)}
    # pen width: median run length over columns with one short run (flat bits)
    lens = [b - a + 1 for rs in col_runs.values() if len(rs) == 1 for a, b in rs]
    pen = int(np.percentile(lens, 20)) if lens else 1
    trim = (pen - 1) / 2
    pts, prev = [], None
    for c in range(w):
        rs = col_runs[c]
        if not rs:
            continue
        if prev is None:
            a, b = max(rs, key=lambda r: r[1] - r[0])
        else:
            a, b = min(rs, key=lambda r: min(abs(r[0] - prev), abs(r[1] - prev)))
        if b - a + 1 > pen:
            a, b = a + trim, b - trim
        else:
            a = b = (a + b) / 2
        entry, exit_ = (a, b) if prev is None or abs(a - prev) <= abs(b - prev) else (b, a)
        pts.append((c, entry, exit_))
        prev = exit_
    return pts, pen


def redraw(pts, shape):
    img = Image.new("1", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(img)
    xy = []
    for c, e, x in pts:
        xy += [(c, e), (c, x)]
    d.line(xy, fill=1, width=1)
    return np.array(img, bool)


def dilate(m):
    out = m.copy()
    out[1:] |= m[:-1]; out[:-1] |= m[1:]
    out[:, 1:] |= out[:, :-1].copy(); out[:, :-1] |= out[:, 1:].copy()
    return out


def troughs(xs, ys):
    """Local minima of a descending-x series, plateaus -> their middle."""
    out, i, n = [], 1, len(ys)
    while i < n - 1:
        j = i
        while j + 1 < n and ys[j + 1] == ys[i]:
            j += 1
        if ys[i - 1] > ys[i] and j + 1 < n and ys[j + 1] > ys[i]:
            k = (i + j) // 2
            out.append((xs[k], ys[k]))
        i = j + 1
    return out


def parse_check(spec, path):
    pairs = []
    if spec:
        for tok in spec.replace(" ", "").split(","):
            if tok:
                a, b = tok.split(":")
                pairs.append((float(a), float(b)))
    if path:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#")[0].split()
                if len(line) >= 2:
                    pairs.append((float(line[0]), float(line[1])))
    return pairs


# ---------------------------------------------------------------------------
def cmd_convert(args):
    img = Image.open(args.image).convert("L")
    grey = np.array(img)
    dark = grey < args.threshold
    failed = False

    try:
        if args.layout == "sdbs":
            box = find_box(dark)
            xcal, ycal, report = sdbs_calibration(dark, box)
        else:
            if not args.box:
                sys.exit("--layout manual needs --box LEFT,TOP,RIGHT,BOTTOM")
            box = tuple(int(v) for v in args.box.split(","))
            xcal, ycal = parse_pairs(args.x, "x"), parse_pairs(args.y, "y")
            report = ["manual calibration"]
    except CalibrationError as e:
        sys.exit(f"{args.image}: calibration failed: {e}\n(use --layout manual)")
    left, top, right, bottom = box
    print(f"{args.image}: {grey.shape[1]}x{grey.shape[0]} px, plot box l={left} t={top} r={right} b={bottom}")
    for line in report:
        print("  calib  " + line)

    mask = np.zeros_like(dark)
    mask[top + 1:bottom, left + 1:right] = dark[top + 1:bottom, left + 1:right]
    mask = drop_small_blobs(mask, args.min_blob)
    pts, pen = extract_trace(mask)
    ncols = right - left - 1
    print(f"  trace  {len(pts)}/{ncols} columns, pen {pen} px")
    if len(pts) < 0.95 * ncols:
        print("  FAIL   trace missing in more than 5% of columns")
        failed = True

    cols = np.array([c + dc for c, _, _ in pts for dc in (-0.25, 0.25)])
    rows = np.array([r for _, e, x in pts for r in (e, x)])
    wn = interp_extrap(cols, *xcal)
    pct = interp_extrap(rows, *ycal)
    if np.any(np.diff(wn) >= 0):
        sys.exit("x calibration is not monotonic")
    step = np.abs(np.gradient(wn, cols))  # cm-1 per px at each point

    # fidelity
    rd = redraw(pts, mask.shape)
    recall = (mask & dilate(rd)).sum() / max(mask.sum(), 1)
    precision = (rd & dilate(mask)).sum() / max(rd.sum(), 1)
    ok = recall >= 0.98 and precision >= 0.98
    failed |= not ok
    print(f"  redraw recall {recall:.4f}, precision {precision:.4f}  {'ok' if ok else 'FAIL (< 0.98)'}")
    print(f"  resolution {step.max():.1f} cm-1/px (max), {step.min():.1f} (min); "
          f"{100 / abs(ycal[0][1] - ycal[0][0]) * abs(ycal[1][1] - ycal[1][0]) / 100:.2f} %T/px")

    check = parse_check(args.check, args.check_file)
    if check:
        tr = troughs(wn, pct)
        tw = np.array([t[0] for t in tr])
        # each trough counts for the nearest listed peak only; a listed peak
        # whose trough was taken by a closer one is a merged close pair
        owner = {}
        for k, (w0, _) in enumerate(check):
            if len(tw):
                j = int(np.argmin(np.abs(tw - w0)))
                if j not in owner or abs(tw[j] - w0) < abs(tw[j] - check[owner[j]][0]):
                    owner[j] = k
        taken = {k: j for j, k in owner.items()}
        dw, dt, pairs = [], [], []
        print(f"  peak check against {len(check)} listed peaks:")
        for k, (w0, t0) in enumerate(check):
            tol = 1.5 * np.interp(w0, wn[::-1], step[::-1])
            j = taken.get(k)
            if j is None or abs(tw[j] - w0) > tol:
                near = [check[owner[jj]][0] for jj in owner if abs(tw[jj] - w0) <= tol and owner[jj] != k]
                why = f"merged with {near[0]:.0f}" if near else f"no trough within {tol:.0f} cm-1"
                print(f"    {w0:6.0f} {t0:5.1f}%  unresolved ({why})")
                continue
            dw.append(tw[j] - w0); dt.append(tr[j][1] - t0); pairs.append((t0, tr[j][1]))
            print(f"    {w0:6.0f} {t0:5.1f}%  -> {tw[j]:7.1f} {tr[j][1]:5.1f}%   "
                  f"dwn {tw[j] - w0:+5.1f}  d%T {tr[j][1] - t0:+5.1f}")
        if dw:
            dw, dt = np.abs(dw), np.array(dt)
            print(f"  matched {len(dw)}/{len(check)}: |dwn| median {np.median(dw):.1f}, max {dw.max():.1f} cm-1; "
                  f"d%T median {np.median(dt):+.1f}, |d%T| max {np.abs(dt).max():.1f}")

    if args.overlay:
        ov = Image.open(args.image).convert("RGB")
        d = ImageDraw.Draw(ov)
        xy = [(c, r) for c, e, x in pts for r in (e, x)]
        d.line(xy, fill=(220, 30, 30), width=1)
        os.makedirs(os.path.dirname(args.overlay) or ".", exist_ok=True)
        ov.save(args.overlay)
        print(f"  overlay -> {args.overlay}")

    meta = {"title": args.name, "cas": "", "axis_label": "Transmittance"}
    frac = pct / 100.0
    if args.out:
        jdx_tool.write_csv(wn, frac, meta, args.out, args.name)
        print(f"  csv    -> {args.out} ({len(wn)} points, {wn[-1]:.0f}-{wn[0]:.0f} cm-1)")
    if args.plain_out:
        jdx_tool.write_plain_csv(wn, frac, meta, args.plain_out)
        print(f"  plain  -> {args.plain_out}")
    if failed:
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("convert", help="one plot image -> archival CSV [+ plain CSV]")
    p.add_argument("image")
    p.add_argument("--name", required=True, help="compound name: CSV header; caps, underscores, no spaces")
    p.add_argument("--out", help="archival CSV path")
    p.add_argument("--plain-out", help="plain CSV path (>=650 cm-1, %%T)")
    p.add_argument("--layout", choices=["sdbs", "manual"], default="sdbs")
    p.add_argument("--box", help="manual: LEFT,TOP,RIGHT,BOTTOM frame pixels")
    p.add_argument("--x", action="append", help="manual: PX=WAVENUMBER (repeat)")
    p.add_argument("--y", action="append", help="manual: PX=%%T (repeat)")
    p.add_argument("--threshold", type=int, default=128, help="grey level below which a pixel is ink (default 128)")
    p.add_argument("--min-blob", type=int, default=6, help="drop ink blobs smaller than this many px (default 6)")
    p.add_argument("--check", help='reference peaks "wn:%%T,wn:%%T,..."')
    p.add_argument("--check-file", help="reference peaks, one 'wn %%T' per line")
    p.add_argument("--overlay", help="save the image with the digitized curve drawn in red")
    p.set_defaults(func=cmd_convert)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
