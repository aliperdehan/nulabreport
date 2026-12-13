#!/usr/bin/env python3
"""Cut the README gallery images from the showcase PDFs.

    python3 examples/showcase/make-gallery.py

Each image is rendered at 400 dpi and shrunk with a Lanczos filter to twice the width
the README shows it at (400 px for the 200 px page thumbnails, 520 px for the 260 px
slides). A browser that has to shrink a large image by 4:1 resamples a hairline rule and
a filled box edge differently, so the footer rule drifted off the page-number box in the
README; at exactly 2:1 (or 1:1 on a high-density screen) it stays level.
Needs poppler's pdftoppm and Pillow.
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "docs" / "img"

# (image, pdf, page, width in px)
IMAGES = [
    ("orgchem-cover", "orgchem", 1, 400),
    ("orgchem-method", "orgchem", 2, 400),
    ("orgchem-results", "orgchem", 3, 400),
    ("orgchem-ir", "orgchem", 4, 400),
    ("qca-calibration", "qca", 2, 400),
    ("qca-plain-page", "qca-plain", 1, 400),
    ("genchem-page", "genchem", 1, 400),
    ("biochem-page", "biochem", 2, 400),
    ("phys-cover", "phys", 1, 400),
    ("phys-page", "phys", 2, 400),
    ("phys-word-cover", "phys-word", 1, 400),
    ("prelab-page", "prelab", 1, 400),
    ("slides-title", "slides", 1, 520),
    ("slides-scheme", "slides", 3, 520),
    ("slides-ir", "slides", 5, 520),
]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for name, pdf, page, width in IMAGES:
            stem = Path(tmp) / name
            subprocess.run(
                ["pdftoppm", "-r", "400", "-f", str(page), "-l", str(page), "-png",
                 "-singlefile", str(HERE / f"{pdf}.pdf"), str(stem)],
                check=True,
            )
            im = Image.open(f"{stem}.png").convert("RGB")
            height = round(im.height * width / im.width)
            im = im.resize((width, height), Image.LANCZOS)
            target = OUT / f"{name}.png"
            im.save(target, optimize=True)
            print(f"{target.relative_to(HERE.parent.parent)}  {width}x{height}  {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
