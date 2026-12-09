#!/usr/bin/env python3
"""Draw the synthetic input images of digitize-demo (img/synthetic_*.png).

Nothing here is measured or copied: every curve is a sum of made-up bands (a band
position is a plain fact about a compound, the drawing is ours), plus what a real scan
adds (a drift, a wandering baseline, fringes in the flat region, the CO2 blip near
2350 cm-1, water-vapour jitter, correlated noise), all seeded so the images are the
same on every run.  They imitate the two
layouts `irspec digitize convert` reads:

  * the clean 1-bit plot of a printed IR spectrum (`--palleros`): a left y axis, a
    bottom x axis with long ticks, the two end values of the y axis printed, the
    band positions written upright under dashes;
  * a full-screen spectrometer window (`--omnic`): grey grid, red curve, white
    background, peak labels in red.

Run from this folder:  python3 make-images.py   (needs matplotlib and pillow).
"""
import math
import os
import random

import numpy as np
from PIL import Image

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
PX = 0.72   # points per pixel at dpi 100


def instrument(wn, rng, scale=1.0, noise=0.18):
    """What a real scan adds to a clean curve, in %T (scale = 1 for a 0-100 axis):
    a slow drift, a baseline that wanders, fringes in the flat region, the CO2 blip near
    2350 cm-1, water-vapour jitter where it absorbs, and correlated noise."""
    span = wn.max() - wn.min()
    t = scale * 1.2 * (wn - wn.mean()) / span * rng.choice([-1, 1])             # drift
    for period in (900.0, 520.0, 310.0):                                        # wander
        t += scale * rng.uniform(0.25, 0.55) * np.sin(2 * np.pi * wn / period + rng.uniform(0, 6.3))
    flat = np.clip((wn - 1900) / 200, 0, 1) * np.clip((3000 - wn) / 200, 0, 1)  # fringes
    t += scale * 0.28 * flat * np.sin(2 * np.pi * wn / 115.0 + rng.uniform(0, 6.3))
    t += scale * (1.3 * np.exp(-(((wn - 2361) / 5) ** 2)) - 0.9 * np.exp(-(((wn - 2337) / 5) ** 2)))
    t += scale * 0.45 * np.exp(-(((wn - 667) / 6) ** 2)) * rng.choice([-1, 1])
    vapour = ((wn > 3500) & (wn < 3950)) | ((wn > 1300) & (wn < 1950))
    t += scale * np.where(vapour, rng.normal(0, 0.32, wn.size), 0.0)
    t += scale * np.convolve(rng.normal(0, noise, wn.size), np.ones(3) / 3, mode="same")
    return t


def spectrum(wn, base, bands, seed, noise=0.18, scale=1.0):
    """%T on the wavenumber array: base minus Gaussian dips (pos, depth, width), plus the
    imperfections of a real scan."""
    rng = np.random.default_rng(seed)
    t = np.full_like(wn, base, dtype=float)
    for pos, depth, width in bands:
        t -= depth * np.exp(-(((wn - pos) / width) ** 2))
    return t + instrument(wn, rng, scale, noise)


def printed_ir(name, size, x_ticks, x_map, y_top, y_bottom, base, bands, labels, seed,
               tilt=0.0, wn_end=None):
    """The 1-bit 'printed spectrum' look."""
    w, h = size
    left, right, top, bottom = 273, w - 1, 48, h - 99
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    lw = 5 * PX
    ax.plot([left, left], [0, bottom + 3], "k", lw=lw, solid_capstyle="butt")
    ax.plot([left, right], [bottom, bottom], "k", lw=lw, solid_capstyle="butt")
    # long x ticks and their numbers
    for v in x_ticks:
        x = x_map(v)
        ax.plot([x, x], [bottom, bottom + 22], "k", lw=lw * 0.8)
        ax.text(x, bottom + 38, f"{v:d}", ha="center", va="top", fontsize=34 * PX,
                family="DejaVu Sans Mono", weight="bold")
    ax.text(right - 30, bottom + 38, "cm$^{-1}$", ha="right", va="top", fontsize=26 * PX,
            weight="bold")
    # y axis: end values and four short ticks between
    for i in range(6):
        y = top + (bottom - top) * i / 5
        ax.plot([left - 16, left], [y, y], "k", lw=lw * 0.8)
    ax.text(left - 24, top, f"{y_top:.2f}", ha="right", va="center", fontsize=34 * PX,
            family="DejaVu Sans Mono", weight="bold")
    ax.text(left - 24, bottom, f"{y_bottom:.2f}", ha="right", va="center", fontsize=34 * PX,
            family="DejaVu Sans Mono", weight="bold")
    ax.text(left - 60, top + 40, "%T", ha="right", va="top", fontsize=34 * PX, weight="bold")
    # the curve
    lo = min(x_ticks) - 0 if wn_end is None else wn_end
    wn = np.linspace(max(x_ticks), lo, (right - left) * 2)
    t = spectrum(wn, base, bands, seed, scale=(y_top - y_bottom) / 80.0)
    xs = np.array([x_map(v) for v in wn])
    ys = top + (y_top - t) / (y_top - y_bottom) * (bottom - top)
    ax.plot(xs, ys, "k", lw=7 * PX, solid_joinstyle="round")
    # printed band positions: a dash under the band, the number upright below it
    # (each label hangs under its own trough; a crowded neighbour steps down a rung)
    last_x, rung = -999.0, 0
    for pos, _ in sorted(labels, key=lambda lv: -lv[0]):
        x = x_map(pos)
        trough = ys[np.abs(wn - pos) < 8].max()
        rung = rung + 1 if x - last_x < 34 else 0
        last_x = x
        y1 = min(trough + 55 + 175 * (rung % 2), bottom - 215)
        ax.plot([x, x], [y1 - 30, y1 - 8], "k", lw=lw * 0.7)
        ax.text(x, y1, f"{pos:.1f}", rotation=90, ha="center", va="top",
                fontsize=34 * PX, family="DejaVu Sans Mono", weight="bold")
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    img = Image.open(path).convert("L")
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, fillcolor=255)
    img = img.point(lambda p: 255 if p > 140 else 0).convert("1")
    img.save(path, optimize=True)
    return path


def spectrometer_window(name, sample, bands, labels, base, seed, broad=()):
    """A generic 1600x900 spectrometer-software window (no vendor icons or branding).

    The layout `irspec digitize convert --omnic` reads: a grey-framed plot panel, grey
    axes with black ticks (x: 4000-500 cm-1 every 500, y: 100 to -20 every 10), a red
    curve, band positions written upright under each trough.
    """
    W, H = 1600, 900
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    grey, ink, navy = "#c8c8c8", "#101010", "#101060"

    def px_x(v):
        return 97 + (4000 - v) * (1457 / 3500)

    def px_y(t):
        return 192 + (100 - t) * 4.633

    ax.add_patch(plt.Rectangle((0, 0), W, 34, color="#34507a"))
    ax.text(14, 17, "Spectrum viewer  -  [Window1]  (synthetic data)", color="white", va="center",
            fontsize=10)
    ax.add_patch(plt.Rectangle((0, 34), W, 118, color="#d4d0c8"))
    ax.text(12, 68, "Sample", va="center", fontsize=10, color="#303030")
    ax.add_patch(plt.Rectangle((0, 152), W, H - 152, color="#d4d0c8"))
    ax.add_patch(plt.Rectangle((36, 154), 1432, 22, facecolor="white", edgecolor="#808080", lw=1))
    ax.text(42, 165, sample, color="red", va="center", fontsize=10)
    ax.add_patch(plt.Rectangle((20, 186), 1560, 618, facecolor="white", edgecolor="#808080", lw=3))
    ax.text(18, 827, "X:(1311.942) Y:(99.354)", va="center", fontsize=9, color="#404040")
    # axes and ticks
    ax.plot([95.5, 95.5], [188, 751], color=grey, lw=3 * PX, solid_capstyle="butt")
    ax.plot([95, 1556], [750.5, 750.5], color=grey, lw=3 * PX, solid_capstyle="butt")
    for t in range(-20, 101, 10):
        y = px_y(t)
        ax.plot([88, 95], [y, y], color=ink, lw=1.2 * PX)
        ax.text(88, y + 1, f"{t}", ha="right", va="center", fontsize=9.2, family="Arial", color=navy)
        if t < 100:
            for k in (1, 2, 3):
                ym = px_y(t + 2.5 * k)
                ax.plot([93, 95], [ym, ym], color=ink, lw=1.2 * PX)
    for v in range(4000, 499, -100):
        x = px_x(v)
        major = v % 500 == 0
        ax.plot([x, x], [751, 758 if major else 753], color=ink, lw=1.2 * PX)
        if major:
            ax.text(x, 767, f"{v}", ha="center", va="center", fontsize=9.2, family="Arial", color=navy)
    ax.text(825, 794, "Wavenumbers (cm-1)", ha="center", va="center", fontsize=10, color="#202020")
    ax.text(35, 470, "% Transmittance", rotation=90, ha="center", va="center", fontsize=10,
            color="#202020")
    # the curve: a sloping baseline, broad humps, and the bands
    wn = np.linspace(4000, 500, 1460)
    rng = np.random.default_rng(seed)
    t = np.interp(-wn, [-4000, -3700, -2800, -2000, -1800, -500], base)
    for pos, depth, width in list(broad) + list(bands):
        t -= depth * np.exp(-(((wn - pos) / width) ** 2))
    t += instrument(wn, rng, 1.6, 0.3)
    ax.plot([px_x(v) for v in wn], [px_y(v) for v in t], color="#ff0000", lw=2.0 * PX,
            solid_joinstyle="round")
    # each label hangs just under its own trough; a crowded neighbour steps down one rung
    last_x, rung = -99.0, 0
    for pos, _ in sorted(labels, key=lambda lv: -lv[0]):
        near = np.abs(wn - pos) < 8
        level = float(t[near].min()) - 3.0
        x = px_x(pos)
        rung = rung + 1 if x - last_x < 14 else 0
        level = max(level - 14.0 * (rung % 3), -6.0)
        last_x = x
        ax.text(x, px_y(level), f"{pos:.2f}", rotation=90, ha="center", va="top",
                fontsize=10, color=navy)
    fig.savefig(os.path.join(OUT, name), dpi=100)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    # model ester: linear x axis, 3500-1000
    def lin(v):
        return 276 + (3500 - v) * 0.7544

    printed_ir(
        "synthetic_ir_ester.png", (2536, 1496), [3500, 3000, 2500, 2000, 1500, 1000], lin,
        72.70, 24.50, 66.0,
        [(3027, 9, 14), (2949, 12, 11), (2850, 5, 9), (1717, 33, 11), (1636, 22, 9),
         (1580, 9, 6), (1450, 15, 8), (1314, 20, 8), (1270, 14, 9), (1203, 19, 7),
         (1170, 27, 8), (1100, 5, 10), (1030, 7, 8), (979, 14, 7), (863, 13, 7),
         (767, 24, 8)],
        [(3027.0, 0.38), (2949.0, 0.46), (1717.0, 0.80), (1636.0, 0.60), (1450.0, 0.56),
         (1314.0, 0.70), (1203.0, 0.50), (1170.0, 0.78), (979.0, 0.58), (863.0, 0.44),
         (767.0, 0.52)],
        seed=11, wn_end=740)

    # model ketone: the x scale changes 2:1 at 2000 cm-1, the scan is tilted 0.18 deg
    def two_to_one(v):
        if v >= 2000:
            return 286 + (4000 - v) * 0.376
        return 286 + 2000 * 0.376 + (2000 - v) * 0.752

    printed_ir(
        "synthetic_ir_ketone.png", (2272, 1460), [4000, 3500, 3000, 2500, 2000, 1500, 1000],
        two_to_one, 54.57, -19.35, 48.0,
        [(3060, 14, 18), (2870, 5, 12), (1648, 52, 12), (1592, 20, 8), (1578, 12, 6),
         (1447, 24, 9), (1318, 22, 9), (1276, 40, 8), (1176, 14, 7), (1150, 10, 6),
         (1075, 8, 8), (1025, 7, 7), (944, 28, 6), (918, 34, 7), (810, 8, 7),
         (704, 44, 8)],
        [(1648.4, 0.80), (1592.5, 0.62), (1447.6, 0.58), (1275.9, 0.74), (943.7, 0.50),
         (917.9, 0.72), (704.0, 0.78)],
        seed=23, tilt=0.18, wn_end=660)
    spectrometer_window(
        "synthetic_omnic_amide.png", "Acetaminophen (synthetic spectrum)",
        [(3325, 38, 40), (3161, 34, 55), (1654, 88, 16), (1611, 80, 14), (1564, 82, 14),
         (1506, 90, 12), (1440, 84, 12), (1369, 72, 12), (1327, 70, 11), (1226, 86, 13),
         (1171, 62, 10), (1107, 52, 9), (1015, 44, 8), (968, 50, 7), (837, 108, 8),
         (808, 70, 6), (796, 62, 5), (714, 64, 8), (684, 70, 7), (625, 74, 6), (604, 60, 5)],
        [(3324.94, 12), (3161.15, 7), (1877.18, 90), (1654.05, -4), (1610.97, -10),
         (1563.68, -3), (1506.18, -6), (1440.31, -1), (1369.14, 6), (1326.61, 10),
         (1225.64, -2), (1171.46, 16), (1107.38, 26), (1014.66, 36), (968.00, 34),
         (837.16, -14), (808.30, -5), (796.17, 2), (713.90, 10), (684.05, 16)],
        base=[99, 97, 78, 90, 98, 96], seed=31,
        broad=[(3250, 40, 380), (1877, 12, 20)])
    spectrometer_window(
        "synthetic_omnic_ether.png", "Phenacetin (synthetic spectrum)",
        [(3285, 40, 35), (3132, 24, 40), (3072, 14, 24), (2982, 12, 14), (2928, 14, 14),
         (2884, 9, 11), (1659, 80, 14), (1607, 62, 11), (1555, 76, 13), (1510, 84, 12),
         (1448, 52, 10), (1306, 48, 10), (1245, 90, 12), (1175, 58, 9), (1116, 46, 9),
         (1047, 74, 10), (969, 30, 7), (923, 24, 7), (838, 86, 8), (785, 46, 7), (744, 40, 7)],
        [(3284.98, 40), (3132.08, 70), (3072.10, 82), (2981.77, 80), (2927.71, 76),
         (2884.32, 82), (1659.31, 2), (1606.54, 12), (1555.10, 0), (1510.0, -6),
         (1447.66, 18), (1306.24, 26), (1245.33, -8), (1174.68, 22), (1116.25, 32),
         (1047.12, 6), (968.51, 44), (923.44, 50), (837.86, -12), (784.77, 26),
         (743.75, 32)],
        base=[99, 98, 92, 95, 98, 97], seed=37, broad=[(3250, 14, 300)])


if __name__ == "__main__":
    main()
