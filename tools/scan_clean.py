#!/usr/bin/env python3
"""
Clean up phone/camera photos of paper documents so they look like flatbed scans,
and compress them under a target file size.

Pipeline per image:
  1. Auto-detect skew (paper edge isn't parallel to frame) and rotate to straighten.
  2. Auto-detect the paper's bounding box (vs. desk/table/background around it)
     and crop tightly to it.
  3. Enhance: autocontrast (fixes shadow gradients / off-white balance),
     + brightness/contrast/sharpness bump for a crisp "scanned" look.
  4. Save a full-resolution lossless PNG, and a resized/quality-tuned JPEG that
     is auto-tuned (width + JPEG quality) to land under --target-kb.

Requires: Pillow, numpy (no OpenCV/ImageMagick needed).

Usage:
    python3 scan_clean.py IN.png OUT.png OUT.jpg [--target-kb 195]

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


def process(path_in, out_png, out_jpg, target_kb=195):
    im = Image.open(path_in).convert("RGB")
    gray = np.array(im.convert("L"), dtype=np.float32)

    angle = estimate_skew_angle(gray)
    if abs(angle) > 0.05:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        gray = np.array(im.convert("L"), dtype=np.float32)

    left, top, right, bottom = find_paper_bbox(gray)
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
    args = ap.parse_args()
    out_png = None if args.no_png else args.out_png
    process(args.in_path, out_png, args.out_jpg, args.target_kb)
