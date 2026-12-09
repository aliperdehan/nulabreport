#!/usr/bin/env python3
"""Draw the synthetic input images of spectra-demo (img/synthetic_*.png).

Nothing here is measured or copied: every line is a made-up peak (a band position is a
plain fact about a compound, the drawing is ours), plus a little seeded noise, so the
images are the same on every run.  They imitate the clean black-on-white layouts that
`irspec spectrum ms` and `irspec spectrum nmr` read:

  * ms: sticks on a left y axis (RA %) and a bottom m/z axis with a tick at every mass,
    the main masses written above their sticks;
  * nmr (13C and 1H): a noisy baseline with the lines, a ruler under it (long ticks with
    their numbers, short ticks between, `ppm` at the right end), optionally a "solvent"
    arrow, expansion insets with their own rulers, integral curves.

Run from this folder:  python3 make-images.py   (needs matplotlib and pillow).
"""
import os

import numpy as np
from PIL import Image

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
PX = 0.72   # points per pixel at dpi 100


def finish(fig, name, tilt=0.0):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    img = Image.open(path).convert("L")
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, fillcolor=255)
    img.point(lambda p: 255 if p > 140 else 0).convert("1").save(path, optimize=True)


def canvas(w, h):
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    return fig, ax


def ms_image(name, peaks, labelled, size=(1300, 840)):
    """Sticks: peaks = [(m/z, RA %)], labelled = the masses written above their sticks."""
    w, h = size
    fig, ax = canvas(w, h)
    left, bottom, top = 175, 735, 14

    def px_x(mz):
        return 178 + (mz - 50) * 9.0

    def px_y(ra):
        return bottom - ra * 6.07

    lw = 4 * PX
    ax.plot([left, left], [top, bottom], "k", lw=lw, solid_capstyle="butt")
    ax.plot([left, 1272], [bottom, bottom], "k", lw=lw, solid_capstyle="butt")
    for ra in range(0, 101, 20):
        y = px_y(ra)
        ax.plot([left - 16, left], [y, y], "k", lw=lw * 0.8)
        ax.plot([1258, 1270], [y, y], "k", lw=lw * 0.8)
        ax.text(left - 26, y, f"{ra}", ha="right", va="center", fontsize=36 * PX, family="Arial",
                weight="bold")
    for mz in range(51, 171):
        x = px_x(mz)
        ax.plot([x, x], [bottom, bottom + 15], "k", lw=lw)
    for mz in range(50, 171, 10):
        ax.text(px_x(mz), bottom + 28, f"{mz}", ha="center", va="top", fontsize=36 * PX,
                family="Arial", weight="bold")
    ax.text(720, 833, "m/z", ha="center", va="bottom", fontsize=36 * PX, family="Arial")
    ax.text(40, 380, "RA (%)", rotation=90, ha="center", va="center", fontsize=34 * PX,
            family="Arial")
    for mz, ra in peaks:
        x = px_x(mz)
        ax.plot([x, x], [bottom, px_y(ra)], "k", lw=4.5 * PX, solid_capstyle="butt")
    for mz in labelled:
        ra = dict(peaks)[mz]
        ax.text(px_x(mz), px_y(ra) - 18, f"{mz}", ha="center", va="bottom", fontsize=34 * PX,
                family="Arial")
    finish(fig, name)


MONO = "DejaVu Sans Mono"


def trace(xs, lines, base, width, seed, noise=1.2):
    """A spectrum trace in pixels: Lorentzian lines (x, height_px) on a noisy baseline."""
    rng = np.random.default_rng(seed)
    y = np.zeros_like(xs, dtype=float)
    for x0, h in lines:
        y += h / (1.0 + ((xs - x0) / width) ** 2)
    y += np.convolve(rng.normal(0, noise, xs.size), np.ones(3) / 3, mode="same")
    return base - y


def ruler(ax, x0, x1, y, px_of, majors, mid_step, minor_step, ppm_lo, ppm_hi, label_fmt,
          ppm_label=True, lab_size=30, lw=4 * PX, lens=(28, 19, 11), unlabelled=()):
    """A ruler: a line, ticks of three lengths, the numbers under the long ones."""
    ax.plot([x0, x1], [y, y], "k", lw=lw, solid_capstyle="butt")
    n = int(round((ppm_hi - ppm_lo) / minor_step))
    for i in range(n + 1):
        v = ppm_lo + i * minor_step
        x = px_of(v)
        major = any(abs(v - m) < minor_step / 2 for m in majors)
        mid = abs(((v - majors[0]) / mid_step) - round((v - majors[0]) / mid_step)) < 1e-6
        ln = lens[0] if major else (lens[1] if mid else lens[2])
        ax.plot([x, x], [y, y + ln], "k", lw=lw * 0.8)
    for m in [m for m in majors if m not in unlabelled]:
        ax.text(px_of(m), y + lens[0] + 8, label_fmt(m), ha="center", va="top", fontsize=lab_size * PX,
                family=MONO, weight="bold")
    if ppm_label:
        ax.text(x1 + 6, y + lens[0] + 8, "ppm", ha="right", va="top", fontsize=(lab_size - 6) * PX,
                family=MONO, weight="bold")


def solvent_callout(ax, x, y_top, size=34):
    """The word 'solvent' and an arrow to the line below it (as a printed figure marks CDCl3)."""
    ax.text(x + 70, y_top - 120, "solvent", ha="center", va="bottom", fontsize=size * PX, family="Arial")
    ax.annotate("", xy=(x + 22, y_top - 14), xytext=(x + 62, y_top - 90),
                arrowprops=dict(arrowstyle="-|>", color="k", lw=3 * PX, mutation_scale=22))


def nmr13c_image(name, size, base_y, px_of, lines, solvent=77.16, insets=(), clip_top=None,
                 callout=True, seed=1, tms=True, solv_h=95):
    """A 13C spectrum: lines = [(ppm, height_px)], insets = [dict(...)] (see below)."""
    w, h = size
    fig, ax = canvas(w, h)
    x_left, x_right = px_of(200) - 3, px_of(0) + 40
    xs = np.arange(x_left, x_right, 0.5)
    allines = [(px_of(p), min(hh, clip_top) if clip_top else hh) for p, hh in lines]
    if solvent:
        for d in (-0.32, 0.0, 0.32):
            allines.append((px_of(solvent + d), solv_h))
    if tms:
        allines.append((px_of(0), 28))
    ys = trace(xs, [], base_y, 0.8, seed)
    ax.plot(xs, ys, "k", lw=3.4 * PX, solid_joinstyle="round")
    for x, hh in allines:                      # the lines: crisp strokes, as a plotter draws them
        ax.plot([x, x], [base_y, base_y - hh], "k", lw=3.4 * PX, solid_capstyle="butt")
    ruler(ax, x_left, x_right + 6, base_y + 48, px_of, list(range(180, 0, -20)), 10, 2, 0, 200,
          lambda v: f"{v:d}", ppm_label=True)
    if solvent and callout:
        solvent_callout(ax, px_of(solvent), base_y - 95)
    for ins in insets:
        ipx = ins["px_of"]
        xs2 = np.arange(ins["x0"], ins["x1"], 0.5)
        y2 = trace(xs2, [(ipx(p), hh) for p, hh in ins["lines"]], ins["base_y"], ins["width"],
                   seed + 7, noise=1.0)
        ax.plot(xs2, y2, "k", lw=4 * PX, solid_joinstyle="round")
        ruler(ax, ins["x0"], ins["x1"], ins["base_y"] + 45, ipx, ins["majors"], ins["mid"],
              ins["minor"], ins["lo"], ins["hi"], ins["fmt"], ppm_label=False, lab_size=28, lens=(24, 15, 10))
    finish(fig, name)


def integral(ax, x_left, x_right, y_start, rise, pad=12):
    """An integral curve: flat, one smooth rise across the multiplet, flat again."""
    xs = np.linspace(x_left - pad, x_right + pad, 400)
    t = np.clip((xs - x_left) / max(x_right - x_left, 1.0), 0, 1)
    ax.plot(xs, y_start - rise * (3 * t ** 2 - 2 * t ** 3), "k", lw=3.2 * PX)


def nmr1h_image(name, size, base_y, px_of, lines, groups, insets, seed=2):
    """A 1H spectrum: lines [(ppm, h_px)], integral groups [(ppm_hi, ppm_lo, rise_px)], insets."""
    w, h = size
    fig, ax = canvas(w, h)
    x_left, x_right = 56, 2392
    xs = np.arange(x_left, x_right, 0.5)
    ys = trace(xs, [(px_of(p), hh) for p, hh in lines], base_y, 0.9, seed, noise=0.0)
    ax.plot(xs, ys, "k", lw=3.4 * PX, solid_joinstyle="round")
    ruler(ax, x_left, x_right, base_y + 48, px_of, list(range(10, 0, -1)), 0.5, 0.1, 0.4, 10.0,
          lambda v: f"{v:d}", ppm_label=True, unlabelled=(10,))
    for i, (hi, lo, rise) in enumerate(groups):
        integral(ax, px_of(hi), px_of(lo), base_y - 105 - 17 * (i % 3), rise)
    for ins in insets:
        ipx = ins["px_of"]
        xs2 = np.arange(ins["x0"], ins["x1"], 0.5)
        y2 = trace(xs2, [(ipx(p), hh) for p, hh in ins["lines"]], ins["base_y"], ins["width"],
                   seed + 3, noise=0.0)
        ax.plot(xs2, y2, "k", lw=3.2 * PX, solid_joinstyle="round")
        ruler(ax, ins["x0"], ins["x1"], ins["base_y"] + 45, ipx, ins["majors"], ins["mid"],
              ins["minor"], ins["lo"], ins["hi"], ins["fmt"], ppm_label=False, lab_size=28,
              lens=(24, 15, 10))
    finish(fig, name)


def main():
    os.makedirs(OUT, exist_ok=True)
    ms_image(
        "synthetic_ms_ester.png",
        [(51, 74), (52, 13), (53, 3), (59, 4), (61, 3), (62, 9), (63, 21), (64, 3), (65, 4),
         (69, 2), (73, 3), (74, 20), (75, 20), (76, 22), (77, 97), (78, 9), (79, 2), (85, 2),
         (86, 2), (87, 3), (88, 2), (89, 3), (91, 15), (92, 2), (98, 3), (99, 2), (101, 6),
         (102, 39), (103, 100), (104, 14), (105, 2), (115, 2), (116, 3), (117, 3), (118, 3),
         (119, 3), (121, 3), (129, 2), (130, 3), (131, 92), (132, 11), (133, 2), (134, 3),
         (144, 3), (147, 4), (161, 10), (162, 37), (163, 7), (164, 2)],
        [51, 63, 77, 91, 103, 131, 162])
    nmr13c_image(
        "synthetic_13c_ester.png", (2448, 672), 560, lambda p: 8 + (200 - p) * 11.85,
        [(167.5, 70), (145.0, 255), (134.6, 90), (130.6, 320), (129.1, 530), (128.3, 495),
         (117.9, 85), (51.9, 200)], seed=3)
    ins_px = lambda p: 940 + (138 - p) * 113.3  # noqa: E731
    nmr13c_image(
        "synthetic_13c_alcohol.png", (2640, 1826), 1510, lambda p: 140 + (200 - p) * 10.5,
        [(137.07, 195), (131.01, 355), (128.99, 700), (128.86, 805), (127.83, 430),
         (126.78, 785), (63.4, 430)],
        insets=[dict(x0=930, x1=2300, base_y=915, px_of=ins_px, width=2.2,
                     lines=[(137.07, 190), (131.01, 350), (128.99, 380), (128.86, 810),
                            (127.83, 430), (126.78, 790)],
                     majors=[138, 136, 134, 132, 130, 128, 126], mid=2.0, minor=0.4, lo=126,
                     hi=138, fmt=lambda v: f"{v:d}")], seed=5)
    nmr13c_image(
        "synthetic_13c_diaryl.png", (2438, 915), 800, lambda p: 8 + (200 - p) * 11.85,
        [(143.8, 160), (128.5, 900), (127.6, 560), (126.5, 900), (76.3, 110)], seed=9, solv_h=190, callout=False)
    px1 = lambda p: 60 + (10 - p) * 242  # noqa: E731
    nmr1h_image(
        "synthetic_1h_ester.png", (2548, 1552), 1435, px1,
        [(7.725, 170), (7.692, 245), (7.529, 130), (7.523, 160), (7.516, 160), (7.511, 120),
         (7.386, 260), (7.381, 300), (7.376, 300), (7.371, 260), (6.466, 255), (6.434, 255),
         (3.805, 1200), (7.27, 25)],
        [(7.74, 7.67, 240), (7.55, 7.49, 480), (7.41, 7.34, 720), (6.49, 6.41, 240),
         (3.83, 3.78, 720)],
        [dict(x0=345, x1=1275, base_y=381, px_of=lambda p: 407 + (7.8 - p) * 1545, width=1.5,
              lines=[(7.7235, 190), (7.6915, 205), (7.534, 90), (7.527, 150), (7.521, 140),
                     (7.515, 150), (7.511, 160), (7.388, 170), (7.382, 185), (7.377, 190),
                     (7.372, 200), (7.27, 15)],
              majors=[7.8, 7.7, 7.6, 7.5, 7.4, 7.3], mid=0.05, minor=0.02, lo=7.24, hi=7.84,
              fmt=lambda v: f"{v:.1f}"),
         dict(x0=1000, x1=1363, base_y=1160, px_of=lambda p: 1123 + (6.5 - p) * 1540, width=1.5,
              lines=[(6.4655, 330), (6.4335, 340)], majors=[6.5, 6.4], mid=0.05, minor=0.02,
              lo=6.36, hi=6.58, fmt=lambda v: f"{v:.1f}")], seed=2)


if __name__ == "__main__":
    main()
