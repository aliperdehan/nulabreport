#!/usr/bin/env python3
"""spectrum_digitize.py -- a mass spectrum or an NMR spectrum published only as a
picture -> CSV for \\labplot, plus a peak table.

    python3 spectrum_digitize.py ms  IMAGE --x-ticks FIRST:STEP --y-ticks FIRST:STEP \\
        --out NAME.csv [--peaks-out NAME_peaks.csv] [--list-out NAME.list] \\
        [--check "51,63,77,..."] [--labels N | --labels "51,77,..."] [--overlay check.png]
    python3 spectrum_digitize.py nmr IMAGE --x-ticks FIRST:STEP [--inset FIRST:STEP ...] \\
        --out NAME.csv [--peaks-out NAME_peaks.csv] [--list-out NAME.list] \\
        [--check "167.5,145.0,..."] [--solvent 77.16] [--overlay check.png]

Self-contained, like this folder's other tools: what a future session needs to
reproduce a conversion is in this docstring, not in a report's notes or in chat.
If you learn something new about an image layout, the fix goes here.

===============================================================================
1. WHAT THIS IS FOR
===============================================================================
Every CHEM212L report so far (LR1-2, LR4-5, LR6) has interpreted the
literature MS and NMR spectra the Palleros manual prints for each experiment.
Until now they were pasted in as PNGs and every number in the report's NMR/MS
tables was read off by hand, pixel by pixel (LR4-5/.notes/nmr_readout.md, the
read-out comments in LR6/parts/70-questions.md). This script does that
read-out from the figure's own axes and writes:

    --out        the trace as CSV for \\labplot:
                 ms:  'mz,intensity' -- one row per stick (integer m/z),
                      relative abundance in % of the y axis.
                 nmr: 'shift,intensity' -- the digitized trace, ppm
                      (descending, left to right as printed), intensity in %
                      of the tallest point of the trace.
                 An inset's trace goes to NAME_inset1.csv, ...
    --peaks-out  the peak table: ms 'mz,intensity,x_px,height_px';
                 nmr 'shift,height,clipped,solvent,axis' (height in % of
                 the tallest peak on its axis; clipped = the line runs off
                 the top of the figure, its height is a lower bound).
    --list-out   the \\labplot peak list, ready to paste (ms: the `apex`
                 form x/apex_y/label_y/name; nmr: the `fan` form, line 1 the
                 ymax it needs); it is printed as well.
Draw them with \\labplot[kind=ms]{csv}{list}{caption} or
\\labplot[kind=nmr, ymax=...]{csv}{list}{caption} (nulabreport v1.28.0+).

Input: the clean 1-bit crops palleros_figs.py writes (black ink on white).
Other figures work if they have the same anatomy (below).

===============================================================================
2. CALIBRATION (both kinds): the tick marks, never the printed numbers
===============================================================================
An axis is a line with tick marks hanging off it: below a horizontal axis,
left of a vertical one. A tick is a run of columns (rows) whose ink continues
straight out of the line, at least 3 px long and no wider than --tick-width
(default 16: Fig. 15.5's thick-pen y ticks are 14 px; the scan leaves a 1-3 px
gap between some ticks and their axis, which is bridged).

The tick GRID is found before anything is numbered (regular()): the spacing
and phase that put the most marks within 0.35 of a spacing of a grid line,
refitted by least squares so the scan's jitter does not throw marks off it
(Fig. 22.12a: marks 7-10 px apart for a nominal 8.5). Marks off the grid are
dropped and reported: a label glyph touching the axis (Fig. 15.5's '100'
block), the foot of a thick stick poking through it. Two marks on one grid
line: the closer one is kept. Every tick carries its grid index from then on,
so a tick lost to the scan never shifts the values after it.

Major ticks are found by PERIOD (split_major()): the ticks at every P-th grid
place (P = 2..12, any phase) that are longest on average against the rest, by
at least 3 px. A ruler can have three overlapping lengths -- Fig. 22.5's are
5-6, 8-10 and 11-15 px, every 2, 10 and 20 ppm -- and the labelled ones are
the longest. If none stands out (Fig. 22.12a: one 5-6 px tick per m/z), every
tick is major.

  --x-ticks FIRST:STEP  value of the first (leftmost) MAJOR tick and the change
                        per major tick: 200:-20 for an NMR ruler whose first
                        long tick is 200 ppm, 40:20 or 51:1 for an m/z axis
                        (Fig. 22.12a's '50' stands at the y axis line, which
                        has no tick mark of its own: the first mark is 51.
                        On an axis with a tick per m/z an off-by-one FIRST
                        comes out the same -- the alignment below shifts
                        the other way -- checked: 50:1 and 51:1 give
                        identical sticks.)
  --y-ticks FIRST:STEP  ms: value of the BOTTOM major tick and the change per
                        major tick upwards, e.g. 0:10 or 0:20.

Values are given, never read: the plotter fonts and the JBIG2 scan defeat
OCR (labels come out as black boxes: Fig. 21.10's 100/80/40/0), and labels
can sit offset from their own ticks (Fig. 15.5's '40' is centred ~30 px right
of its tick; the sticks agree with the TICKS, as --check confirms). Look at
the figure, find the first long tick's label (it is often UNLABELLED: the
rulers of Figs. 15.4 and 21.19 start with an unlabelled 180, Fig. 21.22's
with 160), and say it. The overlay draws the value the script gave every major
tick: READ IT BACK -- a wrong FIRST shifts every value by a whole STEP, and
nothing else in the run can tell (2026-10-11: three of nine 13C figures were
first run with 200:-20 and came out exactly 20 or 40 ppm high).

Fit: each tick's value is FIRST + its grid offset from the first major x STEP
/ (grid steps per major), and a straight line value = a*px + b is fitted
through ALL ticks; its rms and largest residual are printed. Over 0.25 of a
tick step is a warning, over 0.4 stops the run (a mis-numbered tick is off by
half a step or more). The crops' non-square pixels (palleros_figs.py, 2.6 %)
do not matter to a per-axis fit.

===============================================================================
3. MS (Palleros Figs. 15.5, 22.12, ...)
===============================================================================
Anatomy: an L (or a box) of axis lines; the x axis is the lowest long row,
the y axis the leftmost long column (sticks can be longer than 40 % of the
height too, so it is the leftmost); a box's right frame line is not a stick.
The figure is levelled on the x axis first (ir_digitize.deskew_by_xaxis).

Sticks are runs of columns with ink straight up from 2 rows above the x axis
line. Where neighbours touch at their feet (Fig. 15.5's thick pen: 42/43/44,
the 80/81 pair, 137/138 are solid blocks 18-20 px wide) the block is split by
raising the height threshold until each piece is stick-wide, and what is left
of the block once the taller piece is taken, if at least 0.35 m/z wide, is
split on its own (the shorter partner of a fused pair). Each stick is then
followed upwards in its own columns (they may move a column at a time; in a
row fused with a neighbour the edge on that side stays put -- else 138 crept
onto 137), bridging scan gaps of up to --max-gap rows (Fig. 22.12a's 51 is
broken twice). It stops where ink runs more than 3 px past the stick and does
not stand on the axis: a label printed touching the stick's top (Fig. 15.5:
'43', '53', '109', '137', '179' all touch), as opposed to a neighbour, whose
columns stay dark for the next 30 rows down. Position: the median centre of
the stick above its foot. Height: the y axis value at its top (Fig. 15.5 draws
its 0 tick 11 px above the axis line; the TICKS are the scale).

Alignment: sticks stand on integer m/z, so the tall sticks' fractional m/z is
the plotter's pen-to-tick offset (Fig. 22.12a: 0.50 m/z = 4 px, half a tick
step). Near 0.5 the direction is ambiguous and --check decides it: the shift
that makes the most printed labels local-maximum sticks. Then scale and offset
are refitted by least squares on the sticks over 20 % (weighted by height)
against their integers, and every stick is re-rounded (Fig. 15.5's sticks are
placed unevenly, +-3 px; the refit moved 180 off 181). The distance of each
stick over 5 % from its integer is printed: over 0.3 is a warning.

--labels N picks the N tallest local maxima (taller than every stick within 3
m/z); --labels "51,77,..." names them. --check "51,63,..." gives the m/z
values PRINTED on the figure: each must be a stick and a local maximum.

===============================================================================
4. NMR (Palleros Units 15, 21, 22: 13C validated; 1H uses the same rulers)
===============================================================================
Anatomy: the trace, then BELOW it and separated from it a ppm ruler (a line
with ticks hanging under it, labels under those). Expansion insets have their
own shorter ruler higher up (Fig. 21.10). No y axis.

Levelling: on the main ruler, the lowest long line (level_by_ruler) -- not on
the row with the most ink, which on an NMR figure can be the noisy baseline.
Even then a scan is not flat, so each ruler's top edge is FOLLOWED column by
column from the middle of its longest run, both ways, a row per column at
most, bridging breaks of up to 60 px (Fig. 21.10's inset ruler drops 3 px over
its length; Fig. 21.16's main ruler rises 3 px in its last 300 px; Figs. 21.4,
21.7, 21.16 have no unbroken run over half their length). The span is every
stretch of 40 px or more on the line, whatever the gap: a span cut short at a
blotted label would renumber every tick. Ticks hang from the line's own
bottom edge. A 1H spectrum's flat baseline is a long line too, but nothing
hangs under it.

--inset FIRST:STEP, one per inset ruler, top to bottom, calibrates each inset
like --x-ticks. An inset ruler found without one is reported and skipped.

Trace: the ink above each ruler, within its span (the main axis leaves out
each inset's box). The biggest blob is the trace (the baseline noise joins it
into one); other blobs join it only when they lie within 8 rows of it in the
same columns -- the top of a thin line the scan broke off -- and not when they
stand further off, as label leaders do (Fig. 21.16's '19.22' leader ends 180
px above its line and was read as a peak at 17.3 ppm before this rule). Text,
arrows and specks are nowhere near the trace. Each column's whole ink extent,
less half a pen at each end, is written as two points (envelope_trace), so a
peak tip is kept and a broken line is bridged.

Peaks: local maxima of the top edge at least --min-height px above the
baseline (default 6 x the noise, at least 8 px), rising at least half that
above the lower side within 25 px (keeps the second line of a close pair).
Baseline = median of the trace's centre; noise = 1.4826 x MAD of its top
edge. POSITION is taken near the line's FOOT, not its apex (follow_down: the
line followed down to 15 % of its height, at least 12 px above the baseline,
its centre held where it merges with a neighbour): scanned lines bend, and the
ruler is just under the baseline. Fig. 21.16's tall camphor lines run x
2015-2017 at the top and 2010-2012 near the baseline; read at the apex they
came out 0.4-0.6 ppm low, at the foot they match the figure's own printed
19.85/19.22 to 0.02. A line whose top reaches the region's top (within 3 px)
is CLIPPED: its height is a lower bound and its position is read from 12 px
below the cut down.

--solvent PPM (e.g. 77.16 for CDCl3 in 13C, 7.26 in 1H; 39.5 / 2.50 for DMSO-d6)
marks as solvent the peaks within --solvent-window (default 0.5 ppm for 13C,
0.05 for 1H) of the line nearest PPM -- centred on the line the figure shows,
not on PPM, because figures are offset (Fig. 21.10 prints CDCl3 at 77.5-77.8)
and a window wide enough for that around 77.16 also took benzhydrol's CH-OH
line at 76.2 (Fig. 21.7) as solvent. Solvent lines stay in the peak table, get
one mark (below) instead of shift labels, and their offset from PPM is printed (REPORTED, never
applied: the read-out notes found TMS/CDCl3 off by up to 0.7 ppm on some
figures).

Labels (the `fan` style of nulabreport.sty's nmr kind): every non-solvent
main-axis peak gets a rotated \\scriptsize label. Labels closer than --pitch
(default 3.8 mm: the label is 9 pt = 3.2 mm across, and at 3.3 mm, the first
release's pitch, a fanned group read as crowded in review) on a --plot-width cm
axis (13.5: \\labplot) are pushed apart as a group, centred on their lines.
--label-style:
    follow (default since v1.28.1, asked for in review "like the IR labels"):
           each group at its own height, 4 % above the highest point of the
           trace under its lines and labels; a lone line's label stands
           straight over it, a group's leaders rise to a knee 2 % above the
           cluster and slant out to labels 4 % higher.
    top    (v1.28.0): all labels on one level 10 % above the tallest line,
           as a spectrometer prints them.
Printed as x/apex_y/knee_y/label_x/label_y/text with the ymax the call needs
(the highest label's foot + 14 %); --list-out writes the options and the list
to a file.

The solvent is marked once, at the centre of its lines (the review of v1.28.0
found the mark missing: the book prints "solvent" with an arrow).
--solvent-style:
    arrow  (default) the book's own mark: the text (--solvent-label, default
           "solvent"; CDCl$_3$ works) upright over an arrow to the line's top.
           The entry's knee_y is empty, which the package draws as a callout.
           Its place is the first of 4-12 mm right of the line, then left,
           where the text clears the trace and every other label and leader;
           else lifted over them (Fig. 21.7: benzhydrol's CH-OH line at 76.5
           stands 0.9 ppm from the solvent's, and the first try sat on its
           label).
    label  a rotated label like the others, fanned with them.
    none   no mark (the line is still drawn and kept in the peak table).

--tms (default 0) does the same for the reference line: a TMS line within
0.5 ppm (13C; 0.05 on a 1H axis) of the line nearest 0 is kept in the table,
left out of the labels and its offset printed (Fig. 21.4's reads +0.3).

--check "167.5,145.0,..." takes shifts read or printed elsewhere: each is
matched to the nearest peak (on an inset if one covers it, else the main axis)
and the difference printed; over --check-px (default 3 px, what a hand
read-out is good to) is a miss.

Resolution is the image's: a 13C main ruler of 200 ppm over ~2400 px is
~0.08 ppm per px; two lines closer than ~3 px (0.25 ppm) merge.

===============================================================================
5. VERIFICATION printed every run, and what it was validated against
===============================================================================
  a. calibration: tick counts, major spacing, fit residual rms and max (px).
  b. trace (nmr): redraw recall/precision as ir_digitize.py (>= 0.98).
  c. ms: integer-m/z distance of every stick over 5 %.
  d. --check, as above. Exit status 2 if a check fails or the trace check
     does; 1 if calibration fails.
  e. --overlay PATH: the levelled image with the ticks found (blue, major
     ticks labelled with the value assigned), the trace or sticks (red) and
     the peaks (green; solvent orange). LOOK AT IT before trusting a number.

Validated 2026-10-11 on copies of every Palleros MS/13C figure in the CHEM212L
reports (LR1-2, LR4-5, LR6):
    MS  Fig. 22.12a (LR6)  7/7 printed m/z found as local maxima; 58 sticks;
                           heights match the figure (51 74 %, 77 97 %, 103 100 %)
        Fig. 15.5 (LR1-2)  7/7; 87 sticks incl. the fused 80/81 and 137/138
    13C against the hand read-outs on file (|d|, ppm):
        Fig. 22.5  (LR6 nmr-c.csv)      8/8 within 0.11
        Fig. 21.13 (nmr_readout.md)     8/8 within 0.11
        Fig. 21.10 inset                6/6 within 0.02; main 63.5 vs 63.4
        Fig. 21.4                       3 within 0.2; the two clipped lines
                                        +0.24, +0.41
        Fig. 21.7                       4 within 0.26; the two clipped lines
                                        +0.32, +0.37
        Fig. 21.16 printed labels       19.85 -> 19.84, 19.22 -> 19.24
    On clipped lines the figure has no apex to read; the hand read-outs took
    the flat top, this tool the line below the cut. The figure cannot say
    which is right, so it was checked against published benzophenone shifts
    (CDCl3, an RSC supporting-information file found by web search,
    2026-10-11: 196.7, 137.5, 132.4, 130.0, 128.2). The tool's unclipped
    lines read 196.9, 137.7, 132.5, i.e. the figure runs ~+0.1-0.2 high (its
    solvent too: 77.27 for 77.16). Its clipped lines read 130.1 and 128.3,
    the same offset; the flat-top read-outs were 129.7 and 128.1, 0.3 and
    0.1 under. So: below the cut, kept, and flagged '*' in the table.
    Figs. 21.19, 21.22, 15.4 have no read-out on file.

Needs numpy and Pillow; imports ir_digitize.py (same folder) for the shared
image helpers.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ir_digitize import (_runs, components, deskew_by_xaxis, dilate,  # noqa: E402
                         redraw)


class CalibrationError(Exception):
    pass


# ---------------------------------------------------------------------------
# ticks and axes
# ---------------------------------------------------------------------------
def tick_profile(d, edge, lo, hi, outward, maxlen=60, slack=0):
    """Length of the ink run continuing straight out of a horizontal line, per
    column lo..hi. `edge` is the first row past the line on the tick side;
    outward +1 = down (ticks below), -1 = up. With slack > 0 the run may
    start up to that many px past the edge (counted in its length): the scan
    leaves a 1-2 px gap between some of Fig. 15.5's y ticks and their axis."""
    if outward > 0:
        sub = d[edge:edge + maxlen, lo:hi + 1]
    else:
        sub = d[max(edge - maxlen + 1, 0):edge + 1, lo:hi + 1][::-1]
    if sub.shape[0] == 0:
        return np.zeros(hi - lo + 1, int)
    best = np.zeros(sub.shape[1], int)
    for s0 in range(0, slack + 1):
        part = sub[s0:]
        if part.shape[0] == 0:
            break
        L = np.where(part.all(0), part.shape[0], part.argmin(0))
        L = np.where(L > 0, L + s0, 0)
        best = np.maximum(best, L)
    return best


def find_ticks(lens, offset, maxw=12, minlen=3):
    """-> list of (centre px, length) of runs of columns with lens >= minlen
    and no wider than maxw (wider is text, a filled block, or the other axis)."""
    out = []
    for a, b in _runs(np.where(lens >= minlen)[0]):
        if b - a + 1 <= maxw:
            out.append(((a + b) / 2 + offset, int(lens[a:b + 1].max())))
    return out


def split_major(ticks):
    """-> (majors, minors). Majors are the ticks at every P-th place on the
    tick grid (ticks carry their grid index, regular()) that stand out
    longest: the period and phase whose ticks are longest on average against
    the rest, by at least 3 px. By period, not by a length cut-off, because a
    ruler can have three lengths that overlap: Fig. 22.5's ppm ruler has
    5-6 px ticks every 2 ppm, 8-10 px every 10 and 11-15 px every 20 (the
    labelled ones). Fig. 22.12a's 5-7 px y ticks are one class: all major."""
    L = np.array([t[1] for t in ticks], float)
    K = np.array([t[2] for t in ticks])
    best = (3.0, None)
    for P in range(2, 13):
        for ph in range(P):
            on = (K - ph) % P == 0
            if on.sum() < 2 or (~on).sum() < 1:
                continue
            diff = L[on].mean() - L[~on].mean()
            # a longer period must beat a shorter one clearly (P=10 over P=5:
            # 7 px against 5.5 on Fig. 22.5)
            if diff > best[0] + 0.5:
                best = (diff, (P, ph))
    if best[1] is None:
        return ticks, []
    P, ph = best[1]
    return [t for t in ticks if (t[2] - ph) % P == 0], [t for t in ticks if (t[2] - ph) % P]


def regular(ticks, what, report):
    """Keep the marks on the axis's tick grid; drop the rest. Other ink can
    reach the tick zone: a label glyph touching the axis line (Fig. 15.5's
    '100' block, 34 px above the real 100 tick) or the foot of a thick stick
    poking through the x axis (Fig. 15.5, five of them, 0.3-0.4 of a spacing
    off the grid; they are also only 2 px long, under find_ticks' 3). For
    each candidate spacing and starting mark the grid is refitted (least
    squares through the marks within 0.35 of a spacing of it, three times)
    so a scan's jitter (Fig. 22.12a: marks 7-10 px apart for a nominal 8.5,
    up to 0.3 of a spacing off a straight line) does not throw marks off it.
    Two marks on one grid line: the closer one is kept (Fig. 15.5's '100'
    block sits 0.24 of a spacing from the 100 tick). Score: marks on the grid, less
    half a point per grid line inside their span with no mark (so half the
    true spacing, which would also take the stray marks, scores lower)."""
    if len(ticks) < 4:
        return ticks
    p = np.array([t[0] for t in ticks])
    cand = set()
    for k in (1, 2):
        for v in p[k:] - p[:-k]:
            if v > 3:
                cand.add(round(float(v) * 2) / 2)
    best = None
    for m in sorted(cand):
        for ph in p:
            mm, pp = m, ph
            for _ in range(3):
                r = (p - pp) / mm
                k = np.round(r)
                on = np.abs(r - k) <= 0.35
                if on.sum() >= 3 and len(set(k[on])) >= 2:
                    mm, pp = np.polyfit(k[on], p[on], 1)
            r = (p - pp) / mm
            k = np.round(r)
            on = np.abs(r - k) <= 0.35
            for kk in set(k[on]):
                same = np.where(on & (k == kk))[0]
                if len(same) > 1:
                    keep = same[np.argmin(np.abs(r[same] - kk))]
                    on[same] = False
                    on[keep] = True
            hits = int(on.sum())
            if hits < 2:
                continue
            filled = len(set(k[on].astype(int)))
            lines = int(k[on].max() - k[on].min()) + 1
            score = hits - 0.5 * (lines - filled) - 0.5 * (hits - filled)
            if best is None or score > best[0] + 1e-9:
                best = (score, mm, on, k)
    _, m, on, k = best
    for t, keep in zip(ticks, on):
        if not keep:
            report.append(f"  {what}: mark at {t[0]:.0f} px is off the tick grid ({m:.1f} px), dropped")
    k = k - k[on].min()
    return [(t[0], t[1], int(kk)) for t, keep, kk in zip(ticks, on, k) if keep]


def parse_fs(spec, what):
    try:
        a, b = spec.split(":")
        return float(a), float(b)
    except (ValueError, AttributeError):
        raise CalibrationError(f"{what} expects FIRST:STEP, e.g. 180:-20 (got {spec!r})")


def calibrate(ticks, spec, what, report, reverse=False):
    """ticks: (pos, len) along the axis. spec FIRST:STEP for the majors
    (reverse=True: counted from the END, for a y axis whose first value is
    the bottom tick). Every tick gets the value of its place on the tick grid
    (regular()), and a straight line value = a*px + b is fitted through all
    of them. -> a, b, [(major px, value)], worst residual (px)."""
    first, step = parse_fs(spec, what)
    ticks = regular(sorted(ticks), what, report)
    if len(ticks[0]) < 3:                       # fewer than 4 marks: no grid fit
        ticks = [(t[0], t[1], i) for i, t in enumerate(ticks)]
    majors, minors = split_major(ticks)
    if not minors:
        report.append(f"  {what}: all {len(ticks)} ticks are one length ({min(t[1] for t in ticks)}-"
                      f"{max(t[1] for t in ticks)} px): FIRST:STEP applies to EVERY tick")
    if len(majors) < 2:
        raise CalibrationError(f"{what}: found {len(majors)} major ticks (need 2); ticks at "
                               f"{[round(t[0]) for t in ticks]}, lengths {[t[1] for t in ticks]}")
    # Values by place on the grid, not by order: a tick lost to the scan (or
    # dropped as off the grid) must not shift every value after it by a step.
    gk = np.array([t[2] for t in majors])
    gstep = max(int(np.median(np.diff(gk))), 1)
    if np.any((gk - gk[0]) % gstep):
        report.append(f"  WARNING {what}: major ticks are not every {gstep} grid steps: {gk.tolist()}")
    k0 = gk[-1] if reverse else gk[0]
    sub = step / gstep
    allp = np.array([t[0] for t in ticks], float)
    allk = np.array([t[2] for t in ticks], float)
    allv = first + (k0 - allk if reverse else allk - k0) * sub
    a2, b2 = np.polyfit(allp, allv, 1)
    res = (allv - (a2 * allp + b2)) / a2
    worst = float(np.abs(res).max())
    rms = float(np.sqrt(np.mean(res ** 2)))
    mp = np.array([t[0] for t in majors])
    mv = first + (k0 - gk if reverse else gk - k0) * sub
    sp = np.diff(mp)
    report.append(f"  {what}: {len(ticks)} ticks ({len(majors)} major, {gstep - 1} minor between majors), "
                  f"major spacing {sp.mean():.1f} px = {abs(step):g}; "
                  f"{abs(a2):.5f} per px; fit residual rms {rms:.2f}, max {worst:.2f} px")
    # A tick given the wrong value is off by half a step or more; the scan's own
    # jitter (Fig. 22.12a: ticks 7-10 px apart, nominally 8.5) stays near 0.3.
    pxstep = abs(sub / a2)
    if worst > 0.25 * pxstep:
        report.append(f"  WARNING {what}: worst tick {worst:.1f} px off the line "
                      f"({worst / pxstep:.2f} of a step)")
    if worst > 0.4 * pxstep:
        raise CalibrationError(f"{what}: a tick is {worst:.1f} px off the fitted scale "
                               f"({pxstep:.1f} px per tick step) -- a misidentified tick? "
                               f"Look at the overlay.")
    return a2, b2, list(zip(mp, mv)), worst


def long_rows(d, frac):
    """Rows whose longest continuous ink run is at least frac of the width,
    grouped into lines -> [(row_top, row_bottom, col_lo, col_hi)]."""
    h, w = d.shape
    rows = []
    for r in range(h):
        rs = _runs(np.nonzero(d[r])[0])
        if rs:
            a, b = max(rs, key=lambda t: t[1] - t[0])
            if b - a + 1 >= frac * w:
                rows.append((r, a, b))
    out = []
    for r, a, b in rows:
        if out and r - out[-1][1] <= 2 and min(b, out[-1][3]) - max(a, out[-1][2]) > 0.5 * (b - a):
            t, _, lo, hi = out[-1]
            out[-1] = (t, r, min(lo, a), max(hi, b))
        else:
            out.append((r, r, a, b))
    return out


# ---------------------------------------------------------------------------
# overlay
# ---------------------------------------------------------------------------
def _font(size):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def fmt(v, nd):
    return f"{v:.{nd}f}".rstrip("0").rstrip(".") if nd else f"{v:.0f}"


# ---------------------------------------------------------------------------
# MS
# ---------------------------------------------------------------------------
def cmd_ms(args):
    report = []
    grey = np.array(Image.open(args.image).convert("L"))
    grey = deskew_by_xaxis(grey, report)
    d = grey < args.threshold
    h, w = d.shape
    rows = _runs(np.where(d.sum(1) > 0.5 * w)[0])
    cols = _runs(np.where(d.sum(0) > 0.4 * h)[0])
    if not rows or not cols:
        raise CalibrationError("no x axis (a row dark over half the width) or y axis (a column over 40%)")
    xt, xb = rows[-1]
    yl, yr = cols[0]
    # the x axis runs from the y axis to its last dark column on that row
    xr = int(np.nonzero(d[(xt + xb) // 2])[0].max())
    report.append(f"axes: x line rows {xt}-{xb} (to col {xr}), y line cols {yl}-{yr}")

    # x ticks below the x axis, clear of the y axis
    lens = tick_profile(d, xb + 1, yr + 4, xr, +1, slack=2)
    xticks = find_ticks(lens, yr + 4, maxw=args.tick_width)
    ax_, bx_, xmaj, xres = calibrate(xticks, args.x_ticks, "x (m/z)", report)
    # y ticks left of the y axis, from the top frame (if any) down to the x axis
    top = rows[0][1] + 3 if len(rows) > 1 else 0
    lens = tick_profile(d.T, yl - 1, top, xt - 1, -1, slack=3)
    yticks = find_ticks(lens, top, maxw=args.tick_width)
    # the x axis itself is the bottom tick when no tick mark is drawn there
    # (Fig. 22.12a); Fig. 15.5 draws its 0 tick 11 px ABOVE the axis line
    if not yticks or yticks[-1][0] < xt - 15:
        L = max(t[1] for t in yticks) if yticks else 8
        yticks.append(((xt + xb) / 2, L))
    ay_, by_, ymaj, yres = calibrate(yticks, args.y_ticks, "y (%)", report, reverse=True)

    # sticks: ink continuing straight up from the top edge of the x axis
    # (stop short of the x axis's right end: a boxed plot's right frame line
    # stands on it like a stick -- Fig. 22.12a read it as m/z 170 at 19 %)
    right = xr - 6
    for lo_, hi_ in cols[1:]:
        if lo_ >= xr - 20:        # a box's right frame line
            right = min(right, lo_ - 3)
    # The x axis line is 3-4 px thick and, after levelling, still wanders by a
    # row: the profile starts 2 rows above its top so the line itself is
    # never counted as the foot of a stick.
    foot = xt - 2
    up = tick_profile(d, foot, yr + 3, right, -1, maxlen=foot + 1)
    base = (xt + xb) / 2
    sticks = []
    # Sticks are runs of columns with ink straight up from the axis. Where
    # neighbouring sticks touch at their feet (Fig. 15.5's thick pen: 42/43/44
    # and the 80/81 cluster are one block at the axis) the block is split by
    # raising the height threshold until each piece is stick-wide.
    off = yr + 3

    # The shorter of two fused sticks is what is left of the block once the
    # taller one's columns are taken (Fig. 15.5: 80 beside 81, 138 beside
    # 137, solid ink 18-20 px wide): a leftover run at least 0.35 m/z wide
    # is split again on its own.
    min_left = max(4, int(0.35 / abs(ax_)))

    def split(a, b, t):
        if b - a + 1 <= args.max_stick_width:
            return [(a, b)]
        seg = up[a:b + 1]
        t = max(t, int(seg.min())) + 1
        if t > seg.max():
            return []
        out = []
        for c, e in _runs(np.where(seg >= t)[0]):
            out += split(a + c, a + e, t)
        if not out:
            return out
        taken = np.zeros(len(seg), bool)
        for x0, x1 in out:
            taken[max(x0 - a - 1, 0):x1 - a + 2] = True
        for c, e in _runs(np.where(~taken)[0]):
            if e - c + 1 >= min_left and seg[c:e + 1].max() >= args.min_stick and seg[c:e + 1].max() > seg.min() + 2:
                out += split(a + c, a + e, int(seg[c:e + 1].min()))
        return out
    pieces = []
    for a, b in _runs(np.where(up >= args.min_stick)[0]):
        got = split(a, b, args.min_stick)
        if not got:
            report.append(f"  note: a {b - a + 1} px wide ink block at cols {a + off}-{b + off} is not a stick "
                          f"(text?), skipped")
        pieces += got
    near = max(10, int(0.03 * (xt - top)))   # rows above the foot where width is not tested
    for a, b in pieces:
        a += off
        b += off
        width = b - a + 1
        # Follow the stick up. The scan's sticks are 1-3 px lines that wander
        # a column either way and have 1-12 px gaps (JBIG2): Fig. 22.12a's
        # m/z 51 is cols 188-190 and broken at rows 693-704 and 366. So: ink
        # in the stick's own columns continues it (its columns follow it a px
        # at a time; a margin reached into the neighbour on Fig. 15.5, where
        # 52 and 53 are 1 px apart), a gap
        # of up to --max-gap rows is bridged, and it stops where that row's ink
        # runs past the stick on both sides (a label touching its top, as on
        # Fig. 15.5) or at a longer gap.
        pl, pr = a, b              # the stick's columns, followed row by row
        r, last, gap, xs = foot, foot + 1, 0, []
        while r >= 0:
            core = np.nonzero(d[r, pl:pr + 1])[0]
            if len(core):
                c0, c1 = core[0] + pl, core[-1] + pl
                while c0 > 0 and d[r, c0 - 1]:
                    c0 -= 1
                while c1 < w - 1 and d[r, c1 + 1]:
                    c1 += 1
                # Ink running more than 3 px past the stick is either a
                # neighbouring stick merging into it (108 and 109 on Fig. 15.5
                # share their lower 60 px) or a label sitting on its top. A
                # neighbour stands on the axis, so its columns stay dark for
                # the next `sup` rows down; a label's glyphs do not.
                if foot - r > near and (c0 < pl - 3 or c1 > pr + 3):
                    sup = min(30, foot - r)
                    def floating(cols_):
                        return len(cols_) > 0 and not any(d[r:r + sup, j].all() for j in cols_)
                    if (c0 < pl - 3 and floating(range(c0, pl - 1))) or \
                       (c1 > pr + 3 and floating(range(pr + 2, c1 + 1))):
                        break
                # follow a wandering stick by a column at most, never wider
                # than it started (a merged neighbour would widen it)
                # (an edge moves only where the ink ends within a column of
                # it: in a row fused with the neighbour the edge on that side
                # stays put -- else 138 crept a column a row onto 137)
                nl = c0 if c0 >= pl - 1 else pl
                nr = c1 if c1 <= pr + 1 else pr
                if nr - nl + 1 <= width + 1:
                    pl, pr = nl, nr
                last, gap = r, 0
                if foot - r > near:
                    xs.append((pl + pr) / 2)
            else:
                # ink only in the column beside the stick is a neighbour's edge
                # (Fig. 15.5: 53 is 1 px from 52 and 54 px taller), not the stick
                gap += 1
                if gap > args.max_gap:
                    break
            r -= 1
        topr = last
        # position: the median ink centre along the stick, not its foot
        xpos = float(np.median(xs)) if xs else (a + b) / 2
        mzf = ax_ * xpos + bx_
        sticks.append(dict(x=xpos, top=topr, height_px=base - topr, mzf=mzf,
                           ab=ay_ * topr + by_))
    if not sticks:
        raise CalibrationError("no sticks found standing on the x axis")
    # Alignment. Sticks stand on integer m/z, so the fractional part of the
    # tall sticks' m/z is the offset between the plotter's ticks and its pen
    # (Fig. 22.12a: 0.47 m/z = 4 px, half a tick spacing; ir_digitize.py
    # --align finds the same kind of offset on the Palleros IR plots). Near
    # 0.5 the direction is ambiguous; the printed labels (--check) decide it:
    # the shift is the one that makes most of them local-maximum sticks.
    tallest = max(s["ab"] for s in sticks)
    tall = [s for s in sticks if s["ab"] > 0.05 * tallest]
    fr = np.array([s["mzf"] - np.floor(s["mzf"]) for s in tall])
    # circular median of the fractional parts
    ang = np.angle(np.mean(np.exp(2j * np.pi * fr))) / (2 * np.pi) % 1.0
    spread = float(np.median(np.abs(((fr - ang) + 0.5) % 1.0 - 0.5)))
    cands = [-ang, 1 - ang] if ang > 0 else [0.0]
    want = [int(float(v)) for v in args.check.replace(" ", "").split(",") if v] if args.check else []

    def assign(shift):
        out = {}
        for s in sticks:
            t = dict(s, mz=int(round(s["mzf"] + shift)), dev=s["mzf"] + shift - round(s["mzf"] + shift))
            if t["mz"] not in out or t["height_px"] > out[t["mz"]]["height_px"]:
                out[t["mz"]] = t   # two sticks on one m/z: a stick split by a scan gap
        return [out[k] for k in sorted(out)]

    def n_ok(sl):
        by = {s["mz"]: s for s in sl}
        return sum(1 for m in want if m in by and
                   all(t["ab"] <= by[m]["ab"] for t in sl if abs(t["mz"] - m) <= 3))
    if len(cands) > 1 and min(ang, 1 - ang) > 0.2:
        if not want:
            raise CalibrationError(f"the sticks sit {ang:.2f} m/z past the ticks: rounding up or down is "
                                   f"ambiguous. Give --check with the m/z values printed on the figure.")
        shift = max(cands, key=lambda c: n_ok(assign(c)))
    else:
        shift = min(cands, key=abs)
    sticks = assign(shift)
    # Refine: the tall sticks (over 20 % of the tallest) fix the scale and
    # offset by least squares, weighted by height, against the integers they
    # were given -- the ticks are a few px off the pen (Fig. 15.5: 108, 109,
    # 137 sit -3, +1, +2 px off a line through 43 and 179), and a small stick
    # 0.3-0.5 m/z off its integer is then rounded the right way more often.
    ref = [s for s in sticks if s["ab"] > 0.2 * tallest]
    if len(ref) >= 3:
        X = np.array([s["x"] for s in ref])
        Y = np.array([s["mz"] for s in ref], float)
        W = np.array([s["ab"] for s in ref])
        a2, b2 = np.polyfit(X, Y, 1, w=np.sqrt(W))
        res = Y - (a2 * X + b2)
        for s in sticks:
            s["mzf"] = a2 * s["x"] + b2
        sticks = assign(0.0)
        report.append(f"  refit on {len(ref)} tall sticks: scale {a2 / ax_:.4f} x the ticks', "
                      f"residual max {np.abs(res).max():.2f} m/z")
    report.append(f"  align: tall sticks sit {ang:.2f} m/z ({ang / ax_:.1f} px) past the ticks "
                  f"(spread {spread:.2f}); m/z shifted by {shift:+.2f}"
                  + (f", chosen by the printed labels ({n_ok(sticks)}/{len(want)} fit)" if len(cands) > 1 and want else ""))
    tallest = max(s["ab"] for s in sticks)
    bad = [s for s in sticks if s["ab"] > 0.05 * tallest and abs(s["dev"]) > 0.3]
    print(f"spectrum_digitize ms: {os.path.basename(args.image)}")
    for line in report:
        print(line)
    print(f"  sticks: {len(sticks)}, m/z {sticks[0]['mz']}-{sticks[-1]['mz']}; tallest {tallest:.1f} %")
    dev = [abs(s["dev"]) for s in sticks if s["ab"] > 0.05 * tallest]
    print(f"  integer-m/z distance (sticks over 5 %): median {np.median(dev):.2f}, max {max(dev):.2f}"
          + ("" if not bad else f"  WARNING: over 0.3 at m/z {[s['mz'] for s in bad]}"))
    status = 0
    # local maxima within +-3 m/z
    def is_max(s):
        return all(t["ab"] <= s["ab"] for t in sticks if abs(t["mz"] - s["mz"]) <= 3)
    if args.check:
        want = [int(float(v)) for v in args.check.replace(" ", "").split(",") if v]
        by = {s["mz"]: s for s in sticks}
        ok = 0
        for m in want:
            s = by.get(m)
            if s is None:
                print(f"  check m/z {m}: NO STICK")
                status = 2
            elif not is_max(s):
                print(f"  check m/z {m}: stick {s['ab']:.1f} %, but not the tallest within 3 m/z")
                status = 2
            else:
                ok += 1
        print(f"  check: {ok}/{len(want)} printed m/z values are sticks and local maxima")
    if args.labels:
        if "," in args.labels or not args.labels.strip().isdigit():
            lab = [int(float(v)) for v in args.labels.replace(" ", "").split(",") if v]
        else:
            n = int(args.labels)
            lab = sorted((s for s in sticks if is_max(s)), key=lambda s: -s["ab"])[:n]
            lab = sorted(s["mz"] for s in lab)
    else:
        lab = []
    by = {s["mz"]: s for s in sticks}
    entries = []
    for m in lab:
        if m in by:
            ab = by[m]["ab"]
            entries.append(f"{m}/{ab:.1f}/{ab + args.label_gap:.1f}/")
    if entries:
        print("  \\labplot peak list (x/apex_y/label_y/name):")
        print("    " + ",".join(entries))
    if args.list_out:
        with open(args.list_out, "w", encoding="utf-8") as f:
            f.write("\n" + ",".join(entries) + "\n")
    print("  sticks (m/z: %):  " + "  ".join(f"{s['mz']}:{s['ab']:.1f}" for s in sticks if s["ab"] >= 1))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("mz,intensity\n")
            for s in sticks:
                f.write(f"{s['mz']},{s['ab']:.2f}\n")
    if args.peaks_out:
        with open(args.peaks_out, "w", encoding="utf-8") as f:
            f.write("mz,intensity,x_px,height_px\n")
            for s in sticks:
                f.write(f"{s['mz']},{s['ab']:.2f},{s['x']:.1f},{s['height_px']:.0f}\n")
    if args.overlay:
        im = Image.fromarray(grey).convert("RGB")
        dr = ImageDraw.Draw(im)
        fnt = _font(max(14, h // 45))
        every = max(1, len(xmaj) // 15)
        for i, (p, v) in enumerate(xmaj):
            dr.line([(p, xb + 2), (p, xb + (40 if i % every == 0 else 14))], fill=(0, 90, 255), width=1)
            if i % every == 0:   # the value the tick has after alignment
                dr.text((p + 3, xb + 40), fmt(v + shift, 2), fill=(0, 90, 255), font=fnt)
        for p, v in ymaj:
            dr.line([(yl - 40, p), (yl - 2, p)], fill=(0, 90, 255), width=3)
            dr.text((max(yl - 110, 0), p - 20), fmt(v, 2), fill=(0, 90, 255), font=fnt)
        for s in sticks:   # beside the stick, so the original stays visible
            dr.line([(s["x"] + 3, base), (s["x"] + 3, s["top"])], fill=(230, 0, 0), width=2)
            dr.line([(s["x"] - 3, s["top"]), (s["x"] + 6, s["top"])], fill=(230, 0, 0), width=2)
        for m in lab:
            if m in by:
                s = by[m]
                dr.text((s["x"] + 4, s["top"] - 4), str(m), fill=(0, 150, 0), font=fnt)
        im.save(args.overlay)
    return status


# ---------------------------------------------------------------------------
# NMR
# ---------------------------------------------------------------------------
def level_by_ruler(grey, report):
    """Level an NMR figure on its main ppm ruler, the lowest long horizontal
    line (ir_digitize.deskew_by_xaxis levels on the row with the most ink,
    which on an NMR figure can be the noisy baseline: Fig. 22.5 came out
    with its ruler still 3 px off level, split into three short lines).
    The ruler's top edge is fitted column by column (two passes, dropping
    columns over 2 px off: tick labels, the trace touching it)."""
    d = grey < 128
    h, w = d.shape
    sm = np.convolve(d.sum(1), np.ones(7), "same")
    rows = np.where(sm > 0.3 * w * 4)[0]
    if not len(rows):
        return grey
    r = int(rows.max())
    lo, hi = max(r - 12, 0), min(r + 6, h)
    band = d[lo:hi]
    cols = np.where(band.any(0))[0]
    if len(cols) < 0.3 * w:
        return grey
    top = band[:, cols].argmax(0) + lo
    keep = np.ones(len(cols), bool)
    for _ in range(2):
        k, c = np.polyfit(cols[keep], top[keep], 1)
        keep = np.abs(top - (k * cols + c)) <= 2
    ang = float(np.degrees(np.arctan(k)))
    if abs(ang) < 0.02:
        return grey
    im = Image.fromarray((d * 255).astype(np.uint8)).rotate(ang, resample=Image.BICUBIC, fillcolor=0)
    report.append(f"level: ruler tilted {ang:+.3f} degrees ({k * w:+.1f} px over the width); rotated")
    return np.where(np.array(im) > 127, 0, 255).astype(np.uint8)


def find_rulers(d, args, report):
    """Long horizontal lines with >= 8 regular ticks below -> list of dicts,
    bottom (main) first. Each ruler's top edge is followed column by
    column, because the scan is not flat: after the
    figure is levelled on the main ruler, Fig. 21.10's inset ruler still
    drops 3 px over its 1500 px (rows 1095-1096 at the right, 1098-1099 at
    the left). Its span is every column whose ink lies on that line, gaps of
    up to 60 px bridged (the line is broken by the scan: Figs. 21.4, 21.7,
    21.16 have no unbroken run over half their length), and its ticks hang
    from the line's own bottom edge, column by column."""
    h, w = d.shape
    bands = []
    for top, bot, lo, hi in long_rows(d, args.ruler_frac):
        for bd in bands:
            if top - 4 <= bd[1] and bot + 4 >= bd[0] and lo <= bd[3] + 60 and hi >= bd[2] - 60:
                bd[0], bd[1] = min(bd[0], top), max(bd[1], bot)
                bd[2], bd[3] = min(bd[2], lo), max(bd[3], hi)
                break
        else:
            bands.append([top, bot, lo, hi])
    out = []
    for top, bot, lo, hi in bands:
        # Follow the line's top edge column by column from the middle of its
        # longest run, both ways: the edge may move a row per column (a bow or
        # a kink in the scan: Fig. 21.16's ruler rises 3 px in its last 300 px,
        # which neither a straight line nor a quadratic followed), and a break
        # of up to 60 px is bridged at the last row seen (+-2 rows to rejoin).
        x0 = (lo + hi) // 2
        col = d[max(top - 2, 0):bot + 3, x0]
        if not col.any():
            hits = [x for x in range(lo, hi + 1) if d[top:bot + 1, x].any()]
            if not hits:
                continue
            x0 = hits[len(hits) // 2]
            col = d[max(top - 2, 0):bot + 3, x0]
        e0 = int(np.argmax(col)) + max(top - 2, 0)
        edge_of = {x0: e0}
        for step in (1, -1):
            e, gap, x = e0, 0, x0 + step
            while 0 <= x < w and gap <= 60:
                tol = 1 if gap == 0 else 2
                seg = d[max(e - tol, 0):e + tol + 1, x]
                if seg.any():
                    t = int(np.argmax(seg)) + max(e - tol, 0)
                    # the top of the ink there must be a line, not a tick or label
                    # hanging from above: the row above it is empty
                    if t == 0 or not d[t - 1, x]:
                        e, gap = t, 0
                        edge_of[x] = e
                        x += step
                        continue
                gap += 1
                x += step
        oncols = np.array(sorted(edge_of))
        segs, cur = [], [oncols[0], oncols[0]]
        for x in oncols[1:]:
            if x - cur[1] <= 1:
                cur[1] = x
            else:
                segs.append(cur)
                cur = [x, x]
        segs.append(cur)
        segs = [m for m in segs if m[1] - m[0] >= 40]
        if not segs:
            continue
        L, H = min(m[0] for m in segs), max(m[1] for m in segs)
        if H - L < args.ruler_frac * w:
            continue
        span = np.arange(L, H + 1)
        known = np.array(sorted(x for x in edge_of if L <= x <= H))
        edge = np.round(np.interp(span, known, [edge_of[x] for x in known])).astype(int)
        # line thickness: the ink run down from the top edge, median over the span
        th = []
        for x, e in zip(span[::7], edge[::7]):
            n = 0
            while e + n < h and d[e + n, x]:
                n += 1
            if n:
                th.append(n)
        thick = int(np.median(th)) if th else 2
        lens = np.zeros(len(span), int)
        for i, (x, e) in enumerate(zip(span, edge)):
            r = e + thick
            n = 0
            while r + n < h and n < 60 and d[r + n, x]:
                n += 1
            lens[i] = n
        ticks = find_ticks(lens, L, maxw=args.tick_width)
        if len(ticks) < 8:
            continue
        sp = np.diff([t[0] for t in ticks])
        m = np.median(sp)
        if np.mean(np.abs(sp - m) < 0.2 * m) < 0.6:
            continue
        if any(abs(o["top"] - edge.min()) <= 4 and o["lo"] <= H and L <= o["hi"] for o in out):
            continue
        out.append(dict(top=int(edge.min()), bot=int(edge.max()) + thick - 1, lo=int(L), hi=int(H),
                        ticks=ticks, thick=thick))
        if edge.max() - edge.min() >= 2:
            report.append(f"  ruler at rows {edge.min()}-{edge.max()}: not level after levelling "
                          f"({edge[-1] - edge[0]:+d} px end to end, {edge.max() - edge.min()} px high); "
                          f"followed column by column")
    out.sort(key=lambda r: -r["bot"])
    return out


def envelope_trace(mask):
    """-> (col, entry, exit) per column with ink, and the pen width. The
    column's whole ink extent (topmost to bottommost pixel) is the trace
    there, less half a pen at each end; a broken peak (two runs in a column)
    is bridged, not cut at its first run (ir_digitize.extract_trace follows
    one run per column). Entry is the end nearer the previous column's exit,
    so a peak is drawn up one side and down the other."""
    h, w = mask.shape
    cols = np.nonzero(mask.any(0))[0]
    tops = np.array([np.argmax(mask[:, c]) for c in cols])
    bots = np.array([h - 1 - np.argmax(mask[::-1, c]) for c in cols])
    ext = bots - tops + 1
    pen = int(np.percentile(ext, 20)) if len(ext) else 1
    trim = (pen - 1) / 2
    pts, prev = [], None
    for c, t, b_ in zip(cols, tops, bots):
        if b_ - t + 1 > pen:
            a_, z = t + trim, b_ - trim
        else:
            a_ = z = (t + b_) / 2
        if prev is not None and abs(z - prev) < abs(a_ - prev):
            a_, z = z, a_
        pts.append((int(c), a_, z))
        prev = z
    return pts, pen, dict(zip(cols.tolist(), tops.tolist()))


def follow_down(mask, c, r0, r1, pen):
    """Follow a line from row r0 down to row r1 starting at column c; -> the
    line's centre column at r1 (or where it was last seen alone). Where it
    merges with a neighbour (the run is wider than pen + 3) the centre is held.
    Why: scanned lines are not straight. Fig. 21.16's tall camphor lines bend
    by 5 px in their lower third (x 2015-2017 at the top, 2010-2012 near the
    baseline), and the ppm ruler sits just under the baseline, so the foot of
    a line, not its apex, is where the ruler's calibration holds."""
    w = mask.shape[1]
    cl = cr = int(round(c))
    cen = c
    for r in range(int(r0), int(r1) + 1):
        row = mask[r]
        hit = np.nonzero(row[max(cl - 1, 0):min(cr + 2, w)])[0]
        if not len(hit):
            continue
        a = hit[0] + max(cl - 1, 0)
        b = hit[-1] + max(cl - 1, 0)
        while a > 0 and row[a - 1]:
            a -= 1
        while b < w - 1 and row[b + 1]:
            b += 1
        if b - a + 1 > pen + 3:
            continue
        cl, cr, cen = a, b, (a + b) / 2
    return cen


def nmr_peaks(pts, tops, mask, region_top, args, pen=3):
    """pts: (col, entry, exit) of one trace; tops: col -> topmost ink row.
    -> peaks (col, apex_row, height_px, clipped), baseline row, noise px."""
    cols = np.array([p[0] for p in pts])
    topr = np.array([min(p[1], p[2]) for p in pts])
    mid = np.array([(p[1] + p[2]) / 2 for p in pts])
    base = float(np.median(mid))
    noise = 1.4826 * float(np.median(np.abs(topr - np.median(topr))))
    minh = args.min_height if args.min_height else max(8.0, 6 * noise)
    hgt = base - topr
    out = []
    i, n = 0, len(cols)
    k = args.peak_window
    while i < n:
        if hgt[i] < minh:
            i += 1
            continue
        j = i
        while j + 1 < n and topr[j + 1] == topr[i] and cols[j + 1] == cols[j] + 1:
            j += 1
        lo, hi = max(i - k, 0), min(j + k + 1, n)
        if topr[i] <= topr[lo:hi].min():
            c = (cols[i] + cols[j]) / 2
            # prominence: the peak must rise minh/2 above the higher-lying of the
            # two lowest points of the top edge within +-25 px (keeps the second
            # line of a close pair, rejects a bump on a peak's flank)
            wl = topr[max(i - 25, 0):i + 1].max() if i else topr[i]
            wr = topr[j:min(j + 26, n)].max()
            if min(wl, wr) - topr[i] >= minh * 0.5 or hgt[i] >= 4 * minh:
                clipped = tops[int(cols[i])] <= region_top + 3
                if clipped:
                    # The figure cut the peak off: its flat top says nothing
                    # about where it is. Take the middle of the line 12 px
                    # below the cut (the flanks of a tall line are steep).
                    r = int(tops[int(cols[i])]) + 12
                    row = mask[r]
                    c0 = c1 = int(round(c))
                    if row[c0]:
                        while c0 > 0 and row[c0 - 1]:
                            c0 -= 1
                        while c1 < len(row) - 1 and row[c1 + 1]:
                            c1 += 1
                        c = (c0 + c1) / 2
                # position at the foot: 15 % of the peak's height above the
                # baseline, at least 12 px above it (clear of the noise)
                foot = base - max(12.0, 0.15 * hgt[i], 2 * noise)
                apex_row = int(tops[int(round(c))]) if int(round(c)) in tops else int(topr[i])
                if foot > apex_row + 4:
                    c = follow_down(mask, c, apex_row + (12 if clipped else 0), foot, pen)
                out.append((c, float(topr[i]), float(hgt[i]), clipped))
        i = j + 1
    return out, base, noise, minh


def fan_labels(peaks, left, right, width_cm, pitch_mm=3.8, mode="top", trace=None, gap=4.0):
    """Spread rotated labels over the lines of an NMR plot. peaks: (ppm,
    apex %, text), any order; left/right: the axis ends in ppm (left the
    larger). Each label wants to sit over its own line; labels closer than
    pitch_mm (a \\scriptsize rotated label, 7 pt + 2 x 1 pt inner sep = 9 pt
    = 3.2 mm) are pushed apart as a group, centred on their lines, and kept
    inside the axis. width_cm is the plot's width (\\labplot's 14.5 cm picture
    is ~13.5 cm of axis). -> (x, apex_y, knee_y, label_x, label_y, text) per
    peak, label_x in ppm.
    mode "top": every label on one level 10 % above the tallest line, as a
    spectrometer prints them; the leader rises from the line to a knee 4 %
    above the tallest line, then runs straight to its label.
    mode "follow": each group at its own height, like the IR and GC labels:
    gap % above the highest point of the trace (trace: (ppm, %) pairs) under
    the group's lines and labels, so a lone line's label stands just over it
    (a straight leader) and a fanned group's knee clears the whole cluster."""
    if not peaks:
        return []
    span = left - right
    mm = width_cm * 10 / span                  # mm per ppm
    pk = sorted(peaks, key=lambda p: -p[0])     # left to right on the page
    want = [(left - p[0]) * mm for p in pk]      # mm from the left end
    groups = [[i] for i in range(len(pk))]

    def place(g):
        c = np.mean([want[i] for i in g])
        start = c - pitch_mm * (len(g) - 1) / 2
        start = min(max(start, 0), width_cm * 10 - pitch_mm * (len(g) - 1))
        return [start + pitch_mm * k for k in range(len(g))]
    pos = {}
    changed = True
    while changed:
        changed = False
        placed = [place(g) for g in groups]
        for k in range(len(groups) - 1):
            if placed[k + 1][0] - placed[k][-1] < pitch_mm - 1e-9:
                groups[k] += groups.pop(k + 1)
                changed = True
                break
    for g in groups:
        for i, u in zip(g, place(g)):
            pos[i] = u
    out = [None] * len(pk)
    if mode == "top":
        top = max(p[1] for p in pk)
        label_y = round(top + 10)
        for i, (x, a, t) in enumerate(pk):
            out[i] = (x, a, max(top + 4, a + 2), left - pos[i] / mm, label_y, t)
        return out
    tr = np.array(trace if trace else [(p[0], p[1]) for p in pk], dtype=float)
    for g in groups:
        ends = [pos[i] for i in g] + [want[i] for i in g]
        hi_ppm = left - (min(ends) - pitch_mm / 2) / mm
        lo_ppm = left - (max(ends) + pitch_mm / 2) / mm
        under = tr[(tr[:, 0] >= lo_ppm) & (tr[:, 0] <= hi_ppm), 1]
        clear = max([pk[i][1] for i in g] + list(under))
        if len(g) == 1:
            # straight up: the knee sits on the label's foot
            ly = round(clear + gap, 1)
            knee = ly
        else:
            # room for the bend: leaders rise to the knee, then slant out
            knee = round(clear + gap / 2, 1)
            ly = round(knee + 4, 1)
        for i in g:
            x, a, t = pk[i]
            out[i] = (x, a, max(knee, a + 1), left - pos[i] / mm, ly, t)
    return out


def callout(x, a, left, right, width_cm, text, trace, labels=(), pitch_mm=3.8, gap=4.0, rise=8.0,
            char_mm=1.4, label_len=12.0):
    """The book's own solvent mark: the text upright, with an arrow from below
    it to the line's top. The tail stands beside the line, rise % above its
    top, raised further until the text (char_mm per \\scriptsize character,
    centred on the tail) clears the trace by gap %. The side and distance are
    the first of 4, 6, ... 12 mm to the right of the line, then the same to
    the left, where the text misses every other label (labels: fan_labels'
    entries; a rotated label is pitch_mm wide and ~label_len % tall); if none
    does, the nearest place on the right, lifted over the labels in the way
    (Fig. 21.7: benzhydrol's 76.5 line stands 0.9 ppm from the solvent's).
    -> (x, a, None, tail_x, tail_y, text): knee None is written empty, which
    \\Lab@fanpeak draws as a callout."""
    mm = width_cm * 10 / (left - right)
    half = (len(text) * char_mm / 2 + 1) / mm  # ppm either side of the tail
    tr = np.array(trace, dtype=float)
    boxes = [(lx - pitch_mm / 2 / mm, lx + pitch_mm / 2 / mm, ly, ly + label_len) for _, _, _, lx, ly, _ in labels]
    # and each leader's rise, which in the `top` style crosses most of the plot
    boxes += [(px - 0.5 / mm, px + 0.5 / mm, pa, ky) for px, pa, ky, _, _, _ in labels if ky is not None]

    def at(tx):
        under = tr[(tr[:, 0] >= min(tx - half, x)) & (tr[:, 0] <= max(tx + half, x)), 1]
        ty = max(a + rise, (under.max() if len(under) else 0) + gap)
        hit = [b for b in boxes if b[0] < tx + half and b[1] > tx - half and b[2] < ty + 6 and b[3] > ty]
        return ty, hit
    tries = [x - d / mm for d in (4, 6, 8, 10, 12)] + [x + d / mm for d in (4, 6, 8, 10, 12)]
    tries = [t for t in tries if right <= t - half and t + half <= left]
    for tx in tries:
        ty, hit = at(tx)
        if not hit:
            return (x, a, None, tx, round(ty, 1), text)
    tx = tries[0] if tries else x
    ty, hit = at(tx)
    while hit:
        ty = max(b[3] for b in hit) + gap
        hit = [b for b in boxes if b[0] < tx + half and b[1] > tx - half and b[2] < ty + 6 and b[3] > ty]
    return (x, a, None, tx, round(ty, 1), text)


def cmd_nmr(args):
    report = []
    grey = np.array(Image.open(args.image).convert("L"))
    grey = level_by_ruler(grey, report)
    d = grey < args.threshold
    h, w = d.shape
    rulers = find_rulers(d, args, report)
    if not rulers:
        raise CalibrationError("no ppm ruler found (a long line with >= 8 regular ticks below it)")
    main = rulers[0]
    insets = rulers[1:]
    report.append(f"rulers: main rows {main['top']}-{main['bot']} cols {main['lo']}-{main['hi']}; "
                  f"{len(insets)} inset(s)" + "".join(f"; inset rows {r['top']}-{r['bot']} cols {r['lo']}-{r['hi']}"
                                                     for r in insets))
    if len(insets) > len(args.inset or []):
        report.append(f"  WARNING: {len(insets)} inset ruler(s) found but {len(args.inset or [])} --inset given; "
                      f"the uncalibrated ones are skipped (top to bottom order)")
    axes = []
    a, b, maj, res = calibrate(main["ticks"], args.x_ticks, "main ruler (ppm)", report)
    axes.append(dict(name="main", ruler=main, a=a, b=b, maj=maj))
    ins_sorted = sorted(insets, key=lambda r: r["bot"])  # top to bottom
    for k, r in enumerate(ins_sorted):
        if args.inset and k < len(args.inset):
            a, b, maj, res = calibrate(r["ticks"], args.inset[k], f"inset {k + 1} ruler (ppm)", report)
            axes.append(dict(name=f"inset{k + 1}", ruler=r, a=a, b=b, maj=maj))

    # trace regions
    lab_h = args.label_band
    for ax in axes:
        r = ax["ruler"]
        above = [o for o in rulers if o["bot"] < r["top"] and o["hi"] > r["lo"] and o["lo"] < r["hi"]]
        top_lim = max([o["bot"] + lab_h for o in above], default=0) if ax["name"] != "main" else 0
        region = np.zeros_like(d)
        region[top_lim:r["top"] - 2, r["lo"]:r["hi"] + 1] = d[top_lim:r["top"] - 2, r["lo"]:r["hi"] + 1]
        if ax["name"] == "main":
            for o in insets:
                # the inset's whole box: its trace, ruler and labels
                region[:o["bot"] + lab_h, max(o["lo"] - 15, 0):o["hi"] + 16] = False
        comps = [c for c in components(region) if len(c[0]) > 0]
        if not comps:
            raise CalibrationError(f"{ax['name']}: no trace ink above the ruler")
        # The trace is the biggest blob (the baseline noise joins it into one).
        # Other blobs join it only when they sit within 8 rows of it in the
        # same columns: the top of a thin peak the scan broke off (Fig. 21.16's
        # 9.3 ppm line is in two pieces). Label leader lines stand further off
        # (Fig. 21.16's '19.22' leader ends 180 px above its peak) and text,
        # arrows and specks are not over the trace at all.
        comps.sort(key=lambda c: -len(c[0]))
        keep = np.zeros_like(d)
        keep[comps[0]] = True
        rest = comps[1:]
        grown = True
        while grown and rest:
            grown = False
            near_ = keep.copy()
            for _ in range(8):
                near_[:-1] |= near_[1:]
                near_[1:] |= near_[:-1]
            near_[:, 1:] |= near_[:, :-1].copy()
            near_[:, :-1] |= near_[:, 1:].copy()
            left = []
            for rr, cc in rest:
                if near_[rr, cc].any():
                    keep[rr, cc] = True
                    grown = True
                else:
                    left.append((rr, cc))
            rest = left
        ax["mask"] = keep
        ax["top_lim"] = top_lim

    print(f"spectrum_digitize nmr: {os.path.basename(args.image)}")
    for line in report:
        print(line)
    status = 0
    allpeaks = []
    for ax in axes:
        pts, pen, tops = envelope_trace(ax["mask"])
        if not pts:
            raise CalibrationError(f"{ax['name']}: empty trace")
        rd = redraw(pts, ax["mask"].shape)
        reach = 1 + int(np.ceil((pen - 1) / 2))
        tr = ax["mask"]
        recall = (tr & dilate(rd, reach)).sum() / max(tr.sum(), 1)
        prec = (rd & dilate(tr, reach)).sum() / max(rd.sum(), 1)
        ok = recall >= 0.98 and prec >= 0.98
        if not ok:
            status = 2
        peaks, base, noise, minh = nmr_peaks(pts, tops, tr, max(ax["top_lim"], 0), args, pen)
        ax.update(pts=pts, base=base, peaks=peaks)
        span = ax["a"] * np.array([ax["ruler"]["lo"], ax["ruler"]["hi"]]) + ax["b"]
        print(f"  {ax['name']}: {span[0]:.2f} -> {span[1]:.2f} ppm, {abs(ax['a']):.4f} ppm/px; trace "
              f"{len(pts)} columns, pen {pen} px, baseline row {base:.0f}, noise {noise:.1f} px, "
              f"peaks >= {minh:.0f} px: {len(peaks)}; redraw recall {recall:.4f}, precision {prec:.4f}"
              f"{'' if ok else '  FAIL (< 0.98)'}")
        tallest = max((p[2] for p in peaks), default=1)
        for c, ar, hp, clip in peaks:
            allpeaks.append(dict(axis=ax["name"], ppm=ax["a"] * c + ax["b"], hpx=hp, col=c, row=ar,
                                 clipped=clip, rel=100 * hp / tallest, solvent=False, ref=False))
    # solvent
    if args.solvent is not None:
        # The window is centred on the line nearest --solvent within twice its
        # width (the figure's own offset: Fig. 21.10 prints CDCl3 at 77.5-77.8),
        # not on --solvent itself: centred on 77.16 a window wide enough for
        # that also took benzhydrol's CH-OH line at 76.2 (Fig. 21.7) as solvent.
        win = args.solvent_window if args.solvent_window is not None else (0.5 if args.solvent > 20 else 0.05)
        near = [p for p in allpeaks if abs(p["ppm"] - args.solvent) <= 2 * win]
        cen0 = min(near, key=lambda p: abs(p["ppm"] - args.solvent))["ppm"] if near else args.solvent
        sv = [p for p in allpeaks if abs(p["ppm"] - cen0) <= win]
        for p in sv:
            p["solvent"] = True
        if sv:
            main_sv = [p for p in sv if p["axis"] == "main"] or sv
            cen = np.mean([p["ppm"] for p in main_sv])
            print(f"  solvent: {len(sv)} line(s) within {win} ppm of {args.solvent}: "
                  + ", ".join(f"{p['ppm']:.2f}" for p in sv)
                  + f"; centre {cen:.2f} ({cen - args.solvent:+.2f} from {args.solvent}, reported, not applied)")
        else:
            print(f"  solvent: no peak within {win} ppm of {args.solvent}")
    # The reference line (TMS, 0 ppm) is treated like the solvent: in the
    # peak table, out of the labels, its offset reported. Same window rule;
    # the axis's span tells 13C (0.5 ppm) from 1H (0.05).
    if args.tms is not None:
        span = abs(axes[0]["a"]) * (axes[0]["ruler"]["hi"] - axes[0]["ruler"]["lo"])
        win = 0.5 if span > 30 else 0.05
        near = [p for p in allpeaks if p["axis"] == "main" and abs(p["ppm"] - args.tms) <= 2 * win]
        if near:
            ref = min(near, key=lambda p: abs(p["ppm"] - args.tms))
            for p in allpeaks:
                if p["axis"] == "main" and abs(p["ppm"] - ref["ppm"]) <= win and not p["solvent"]:
                    p["ref"] = True
            print(f"  reference: line at {ref['ppm']:.2f} ({ref['ppm'] - args.tms:+.2f} from {args.tms:g}, "
                  f"reported, not applied); left out of the labels")
    nd = args.decimals
    print("  peaks (ppm, height % of the tallest on its axis; * clipped, s solvent, r reference):")
    for ax in axes:
        pk = [p for p in allpeaks if p["axis"] == ax["name"]]
        print(f"    {ax['name']}: " + "  ".join(
            f"{p['ppm']:.{nd}f}({p['rel']:.0f}{'*' if p['clipped'] else ''}{'s' if p['solvent'] else ''}"
            f"{'r' if p['ref'] else ''})"
            for p in sorted(pk, key=lambda p: -p["ppm"])))
    if args.check:
        want = [float(v) for v in args.check.replace(" ", "").split(",") if v]
        ok = 0
        for v in want:
            # prefer an inset that covers v (finer scale), else the main axis
            cand = []
            for ax in axes[::-1]:
                lo_, hi_ = sorted(ax["a"] * np.array([ax["ruler"]["lo"], ax["ruler"]["hi"]]) + ax["b"])
                if lo_ <= v <= hi_:
                    cand = [p for p in allpeaks if p["axis"] == ax["name"]]
                    tol = args.check_px * abs(ax["a"])
                    break
            if not cand:
                print(f"  check {v}: outside every axis")
                status = 2
                continue
            p = min(cand, key=lambda p: abs(p["ppm"] - v))
            dv = p["ppm"] - v
            good = abs(dv) <= tol
            ok += good
            print(f"  check {v:.{nd}f}: {p['axis']} {p['ppm']:.{nd + 1}f} ({dv:+.{nd + 1}f})"
                  + ("" if good else f"  MISS (> {args.check_px:g} px = {tol:.3f})"))
            if not good:
                status = 2
        print(f"  check: {ok}/{len(want)} within {args.check_px:g} px")

    def entry(e):
        x, ay, ky, lx, ly, t = e
        return f"{x:.{nd}f}/{ay:.1f}/{'' if ky is None else f'{ky:.1f}'}/{lx:.2f}/{ly:g}/{t}"

    # One peak list per axis: an inset is drawn as a \\labplot of its own (its
    # CSV is NAME_inset1.csv, its list NAME_inset1.list), labelled the same way.
    for ax in axes:
        pts_, base_ = ax["pts"], ax["base"]
        hm = max(base_ - min(p[1], p[2]) for p in pts_)
        shifts = [ax["a"] * p[0] + ax["b"] for p in pts_]
        # the trace as (ppm, % of the plot's 100), what a label must clear
        trace = [(ax["a"] * c + ax["b"], 100 * (base_ - min(e, x)) / hm) for c, e, x in pts_]
        on = [p for p in allpeaks if p["axis"] == ax["name"]]
        lab = sorted((p for p in on if not p["solvent"] and not p["ref"]), key=lambda p: -p["ppm"])
        entries = [(float(f"{p['ppm']:.{nd}f}"), 100 * p["hpx"] / hm, "") for p in lab]
        sv = [p for p in on if p["solvent"]]
        arrow = None
        if sv and args.solvent_style != "none":
            # one mark for the whole multiplet, at its centre and its tallest line
            sx = round(float(np.mean([p["ppm"] for p in sv])), nd)
            sa = max(100 * p["hpx"] / hm for p in sv)
            if args.solvent_style == "label":
                entries.append((sx, sa, args.solvent_label))
            else:
                arrow = (sx, sa)
        fan = fan_labels(entries, max(shifts), min(shifts), args.plot_width, pitch_mm=args.pitch,
                         mode=args.label_style, trace=trace)
        if arrow:
            fan.append(callout(*arrow, max(shifts), min(shifts), args.plot_width, args.solvent_label, trace,
                               labels=fan, pitch_mm=args.pitch))
        ymax = None
        if fan:
            # ymax: the highest label's foot plus a rotated label's length (~11 %);
            # a callout's upright text needs less (~5 %)
            ymax = round(max(e[4] + (5 if e[2] is None else 14) for e in fan))
            print(f"  \\labplot peak list, {ax['name']} (fan: x/apex_y/knee_y/label_x/label_y/text; "
                  f"labels '{args.label_style}', pass ymax={ymax:g}):")
            print("    " + ",".join(entry(e) for e in fan))
        if args.list_out:
            path = args.list_out
            if ax["name"] != "main":
                root, ext = os.path.splitext(args.list_out)
                path = f"{root}_{ax['name']}{ext}"
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"ymax={ymax:g}\n" if fan else "\n")
                f.write(",".join(entry(e) for e in fan) + "\n")
    main_ax = axes[0]
    pts = main_ax["pts"]
    base = main_ax["base"]
    hmax = max(base - min(p[1], p[2]) for p in pts)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("shift,intensity\n")
            for c, e, x in pts:
                for r in ((e, x) if e != x else (e,)):
                    f.write(f"{main_ax['a'] * c + main_ax['b']:.4f},{100 * (base - r) / hmax:.2f}\n")
        for ax in axes[1:]:
            root, ext = os.path.splitext(args.out)
            path = f"{root}_{ax['name']}{ext}"
            bx = ax["base"]
            hm = max(bx - min(p[1], p[2]) for p in ax["pts"])
            with open(path, "w", encoding="utf-8") as f:
                f.write("shift,intensity\n")
                for c, e, x in ax["pts"]:
                    for r in ((e, x) if e != x else (e,)):
                        f.write(f"{ax['a'] * c + ax['b']:.4f},{100 * (bx - r) / hm:.2f}\n")
            print(f"  {ax['name']} trace -> {path}")
    if args.peaks_out:
        with open(args.peaks_out, "w", encoding="utf-8") as f:
            f.write("shift,height,clipped,solvent,reference,axis\n")
            for p in sorted(allpeaks, key=lambda p: (p["axis"], -p["ppm"])):
                f.write(f"{p['ppm']:.{nd + 1}f},{p['rel']:.1f},{int(p['clipped'])},{int(p['solvent'])},"
                        f"{int(p['ref'])},{p['axis']}\n")
    if args.overlay:
        im = Image.fromarray(grey).convert("RGB")
        dr = ImageDraw.Draw(im)
        fnt = _font(max(16, w // 90))
        for ax in axes:
            rb = ax["ruler"]["bot"]
            for p, v in ax["maj"]:
                dr.line([(p, rb + 2), (p, rb + 30)], fill=(0, 90, 255), width=3)
                dr.text((p + 4, rb + 28), fmt(v, 2), fill=(0, 90, 255), font=fnt)
            ys, xs = np.nonzero(ax["mask"])
            px = im.load()
            for y, x in zip(ys, xs):
                px[int(x), int(y)] = (230, 0, 0)
            for p in [q for q in allpeaks if q["axis"] == ax["name"]]:
                col = (0, 150, 0) if not p["solvent"] else (200, 120, 0)
                dr.line([(p["col"], p["row"] - 4), (p["col"], p["row"] - 22)], fill=col, width=3)
                dr.text((p["col"] + 3, p["row"] - 46), f"{p['ppm']:.{nd}f}", fill=col, font=fnt)
        im.save(args.overlay)
    return status


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("image")
    common.add_argument("--x-ticks", required=True, help="FIRST:STEP of the major x ticks, left to right")
    common.add_argument("--out", help="CSV for \\labplot")
    common.add_argument("--peaks-out", help="peak table CSV")
    common.add_argument("--check", help="comma list of values printed on / read off the figure")
    common.add_argument("--overlay", help="save the levelled image with ticks, trace and peaks drawn")
    common.add_argument("--list-out", help="write the \\labplot peak list to a file: line 1 the extra "
                                           "\\labplot options it needs (nmr: ymax=...), line 2 the list")
    common.add_argument("--threshold", type=int, default=128)
    common.add_argument("--tick-width", type=int, default=16,
                        help="widest run counted as a tick (px; Fig. 15.5's thick-pen y ticks are 14)")
    common.add_argument("--label-gap", type=float, default=4.0,
                        help="label_y = apex + this (y-axis %%) in the printed peak list")
    p = sub.add_parser("ms", parents=[common], help="stick mass spectrum")
    p.add_argument("--y-ticks", required=True, help="FIRST:STEP of the major y ticks, from the bottom up")
    p.add_argument("--labels", help="N (the N tallest local maxima) or a comma list of m/z")
    p.add_argument("--min-stick", type=int, default=3, help="shortest stick (px)")
    p.add_argument("--max-stick-width", type=int, default=14, help="widest stick (px)")
    p.add_argument("--max-gap", type=int, default=14, help="longest scan gap bridged in a stick (rows)")
    p.set_defaults(func=cmd_ms)
    p = sub.add_parser("nmr", parents=[common], help="NMR trace on a ppm ruler")
    p.add_argument("--inset", action="append", help="FIRST:STEP for an inset ruler (repeat, top to bottom)")
    p.add_argument("--solvent", type=float, help="solvent shift, e.g. 77.16 (13C CDCl3) or 7.26 (1H)")
    p.add_argument("--solvent-window", type=float,
                   help="ppm either side of the solvent line (default 0.5 for 13C, 0.05 for 1H)")
    p.add_argument("--tms", type=float, default=0.0,
                   help="reference line (default 0, TMS): kept out of the labels, offset reported")
    p.add_argument("--min-height", type=float, help="smallest peak (px above the baseline)")
    p.add_argument("--check-px", type=float, default=3.0,
                   help="--check tolerance in px of the axis (default 3: a hand read-out's own +-2-3 px)")
    p.add_argument("--peak-window", type=int, default=3, help="a peak is the highest within +- this many columns")
    p.add_argument("--blob-frac", type=float, default=0.02)
    p.add_argument("--ruler-frac", type=float, default=0.15, help="shortest ruler, fraction of the width")
    p.add_argument("--label-band", type=int, default=70, help="height of a ruler's tick labels below it (px)")
    p.add_argument("--decimals", type=int, default=1)
    p.add_argument("--plot-width", type=float, default=13.5,
                   help="width of the plot's axis in cm, for spreading the labels (default 13.5: \\labplot)")
    p.add_argument("--label-style", choices=["follow", "top"], default="follow",
                   help="follow: each label (or fanned group) just above its own lines; "
                        "top: all on one level above the tallest line")
    p.add_argument("--pitch", type=float, default=3.8,
                   help="closest two labels may stand, mm (default 3.8: a rotated \\scriptsize label is 3.2)")
    p.add_argument("--solvent-style", choices=["arrow", "label", "none"], default="arrow",
                   help="how the solvent line is marked: arrow (the book's own, upright text and an "
                        "arrow), label (a rotated label like the others), none")
    p.add_argument("--solvent-label", default="solvent", help="text of the solvent mark (e.g. CDCl$_3$)")
    p.set_defaults(func=cmd_nmr)
    args = ap.parse_args()
    try:
        sys.exit(args.func(args))
    except CalibrationError as e:
        print(f"spectrum_digitize: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
