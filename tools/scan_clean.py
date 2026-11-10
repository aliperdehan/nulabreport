#!/usr/bin/env python3
"""
Clean up phone/camera photos of paper documents so they look like flatbed scans,
and compress them under a target file size.

Pipeline per image:
  1. Auto-detect skew (paper edge isn't parallel to frame) and rotate to straighten.
  2. Auto-detect the paper's bounding box (vs. desk/table/background around it)
     and crop tightly to it. A box smaller than --min-paper-frac of the frame
     (default 0.30) is not trusted: the tool says so on stderr, naming the box,
     and takes the whole frame instead (v1.31.1). A strong shadow across the
     page did this: the box came out 9 pixels high and the JPEG 3 KB, silently.
  3. Enhance: autocontrast (fixes shadow gradients / off-white balance),
     + brightness/contrast/sharpness bump for a crisp "scanned" look.
  4. Save a full-resolution lossless PNG, and a resized/quality-tuned JPEG that
     is auto-tuned (width + JPEG quality) to land under --target-kb.

Requires: Pillow, numpy (no OpenCV/ImageMagick needed).

Usage:
    python3 scan_clean.py IN.png OUT.png OUT.jpg [--target-kb 195] [--min-paper-frac 0.30]

  --min-paper-frac F: the smallest share of the (straightened) frame that the
    detected paper box may cover before it is distrusted and the whole frame is
    used (default 0.30, the 30 % the report of the 9-pixel box suggested; a real
    page photo covers 0.8-0.95 of its frame). 0 turns the check off.

Tuning knobs (see constants below) if detection goes wrong on a page:
  - THRESH: brightness (0-255) that separates "paper" from "table/background".
    Raise it if a shadow on the desk is still being treated as paper; lower it
    if part of the white paper margin is being cut off.
  - MIN_RUN: how many consecutive bright/dark rows or columns are needed before
    a paper/table transition is trusted. Prevents a single line of text (a thin
    dark streak) from being mistaken for the page edge.
  - MARGIN_FRAC: extra inward safety trim (fraction of image size) applied
    after the paper bbox is found, since the paper photo may still be a little
    rotated even after the deskew step, leaving thin table slivers at corners.
"""
import sys
import io
import math
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, ImageEnhance

THRESH = 170
MIN_RUN = 25
MIN_RUN_SKEW = 15
MARGIN_FRAC = 0.01
MIN_PAPER_FRAC = 0.30    # the default of --min-paper-frac (see the docstring)
JPEG_WIDTHS = [1300, 1200, 1100, 1000, 900, 800]
JPEG_QUALITIES = [80, 75, 70, 65, 60, 55, 50, 45]


def find_boundary(means, thresh, min_run, from_start):
    """Walk in from one edge of a 1D brightness profile and return the index
    where a *sustained* run of `min_run` bright samples begins — i.e. the
    paper edge, robust to thin dark text lines that dip below `thresh`."""
    n = len(means)
    idx_range = range(n) if from_start else range(n - 1, -1, -1)
    consecutive_bright = 0
    run_start = None
    for i in idx_range:
        if means[i] > thresh:
            if consecutive_bright == 0:
                run_start = i
            consecutive_bright += 1
            if consecutive_bright >= min_run:
                return run_start
        else:
            consecutive_bright = 0
            run_start = None
    return None


def estimate_skew_angle(gray_arr):
    """Sample the top paper edge at many x positions and fit a line to it to
    get the rotation angle, dropping outliers (e.g. a torn/curled corner)."""
    h, w = gray_arr.shape
    xs = np.linspace(int(w * 0.15), int(w * 0.85), 40).astype(int)
    pts = []
    for x in xs:
        b = find_boundary(gray_arr[:, x], THRESH, MIN_RUN_SKEW, from_start=True)
        if b is not None and b < h * 0.4:
            pts.append((x, b))
    if len(pts) < 8:
        return 0.0
    pts = np.array(pts, dtype=np.float64)
    a, c = np.polyfit(pts[:, 0], pts[:, 1], 1)
    resid = pts[:, 1] - (a * pts[:, 0] + c)
    std = resid.std() + 1e-6
    keep = np.abs(resid) < 2 * std
    if keep.sum() >= 6:
        a, c = np.polyfit(pts[keep, 0], pts[keep, 1], 1)
    return math.degrees(math.atan(a))


def find_paper_bbox(gray_arr):
    h, w = gray_arr.shape
    row_means = gray_arr.mean(axis=1)
    col_means = gray_arr.mean(axis=0)
    top = find_boundary(row_means, THRESH, MIN_RUN, from_start=True) or 0
    bottom = find_boundary(row_means, THRESH, MIN_RUN, from_start=False) or (h - 1)
    left = find_boundary(col_means, THRESH, MIN_RUN, from_start=True) or 0
    right = find_boundary(col_means, THRESH, MIN_RUN, from_start=False) or (w - 1)
    mh, mw = int(h * MARGIN_FRAC), int(w * MARGIN_FRAC)
    top = min(top + mh, h)
    bottom = max(bottom - mh, 0)
    left = min(left + mw, w)
    right = max(right - mw, 0)
    return left, top, right, bottom


def check_paper_bbox(box, size, min_frac, name="scan_clean"):
    """Return `box` (left, top, right, bottom) if it covers at least `min_frac`
    of a frame of `size` (width, height); otherwise warn on stderr, naming the
    box, and return the whole frame. An inverted box counts as empty."""
    left, top, right, bottom = box
    w, h = size
    frac = max(0, right - left) * max(0, bottom - top) / float(w * h)
    if frac >= min_frac:
        return box
    print(f"scan_clean.py: WARNING: {name}: the paper box {left},{top},{right},{bottom} covers "
          f"{100 * frac:.1f} % of the {w}x{h} frame, less than --min-paper-frac {min_frac:g}; "
          f"taking the whole frame instead", file=sys.stderr)
    return 0, 0, w, h


def process(path_in, out_png, out_jpg, target_kb=195, min_paper_frac=MIN_PAPER_FRAC):
    im = Image.open(path_in).convert("RGB")
    gray = np.array(im.convert("L"), dtype=np.float32)

    angle = estimate_skew_angle(gray)
    if abs(angle) > 0.05:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        gray = np.array(im.convert("L"), dtype=np.float32)

    left, top, right, bottom = check_paper_bbox(find_paper_bbox(gray), im.size, min_paper_frac, path_in)
    cropped = im.crop((left, top, right, bottom))

    enhanced = ImageOps.autocontrast(cropped, cutoff=1)
    enhanced = ImageEnhance.Brightness(enhanced).enhance(1.08)
    enhanced = ImageEnhance.Contrast(enhanced).enhance(1.15)
    enhanced = ImageEnhance.Sharpness(enhanced).enhance(1.3)
    if out_png:
        enhanced.save(out_png)

    best = None
    width = q = sz_kb = None
    for width in JPEG_WIDTHS:
        w0, h0 = enhanced.size
        resized = enhanced.resize((width, int(h0 * width / w0)), Image.LANCZOS)
        for q in JPEG_QUALITIES:
            buf = io.BytesIO()
            resized.save(buf, "JPEG", quality=q)
            sz_kb = len(buf.getvalue()) / 1024
            if sz_kb <= target_kb:
                best = (width, q, sz_kb, buf.getvalue())
                break
        if best:
            break
    if best is None:
        best = (width, q, sz_kb, buf.getvalue())
    Path(out_jpg).write_bytes(best[3])
    print(f"{path_in}: skew={angle:.3f}deg bbox={left},{top},{right},{bottom} "
          f"-> {out_jpg} width={best[0]} q={best[1]} size={best[2]:.0f}KB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("in_path")
    ap.add_argument("out_png", nargs="?", default=None,
                     help="full-res lossless PNG output (omit with --no-png)")
    ap.add_argument("out_jpg")
    ap.add_argument("--target-kb", type=float, default=195)
    ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--min-paper-frac", type=float, default=MIN_PAPER_FRAC, metavar="F",
                    help="a detected paper box covering less than this share of the frame is "
                         "distrusted: warn and take the whole frame (default %(default)s; 0 = off)")
    args = ap.parse_args()
    if not 0 <= args.min_paper_frac <= 1:
        ap.error("--min-paper-frac must be between 0 and 1")
    out_png = None if args.no_png else args.out_png
    process(args.in_path, out_png, args.out_jpg, args.target_kb, args.min_paper_frac)
