#!/usr/bin/env python3
"""Regenerate the rendered crops used in docs/nulabreport-manual.tex.

Every figure in the manual is a crop of a page from a PDF the package itself
produces (examples/*.pdf, built by examples/build.sh from examples/tex/; templates/*/*.pdf), so the pictures show what the
commands really give and can be regenerated after any package change:

    python3 docs/figures/make_figures.py          # all
    python3 docs/figures/make_figures.py ir chem  # only names containing these

Needs: pdftocairo (poppler), pdfcrop and pdflatex (TeX Live), and lualatex for
the few sources built on the fly (colour schemes; any example PDF that is
missing). Output is vector: docs/figures/*.pdf (text stays text). Regions are (x0, y0, x1, y1) in inches from the
page's top-left corner; after a layout change, view the PNGs and adjust.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent.parent
EX, TPL = PKG / "examples", PKG / "templates"

# name -> (pdf, page, x-range in inches, how to find the vertical range).
# The vertical range is anchored on text in the PDF, so it survives layout
# changes:
#   ("above", "Figure 1.", H[, extra]) the H inches that END with that line
#                                      (+ `extra` inches for a 2nd caption line),
#                                      never higher than the 1 in header margin
#   ("between", "start", "end", n)     from the n-th line containing `start`
#                                      to the first later line containing `end`;
#                                      a 5th item "excl" stops ABOVE the end line
#   ("abs", y0, y1)                    plain inches from the page top
# All text matches are case-insensitive substrings of one printed line.
CROPS = {
    "titleblock-form":    (EX / "markdown-authoring-demo.pdf", 1, (0.85, 7.95), ("abs", 0.35, 1.75)),
    "titlepage":          (TPL / "CHEM212L/report.pdf", 1, (0.9, 7.4), ("abs", 1.2, 10.9)),
    "headings-house":     (EX / "latex-quickstart.pdf", 2, (0.9, 7.4), ("between", "introduction", "glassware", 1)),
    "headings-latex":     (EX / "latex-quickstart-latexheadings.pdf", 2, (0.9, 7.4), ("between", "introduction", "materials", 1)),
    "chemicals":          (EX / "chemicals-demo.pdf", 1, (0.85, 7.6), ("between", "solubility", "table 1.", 1)),
    "chemicals-conc":     (EX / "chemicals-demo.pdf", 1, (0.85, 7.6), ("between", "solubility", "table 2.", 2)),
    "table-booktabs":     (EX / "tables-schemes-demo.pdf", 1, (0.85, 7.6), ("between", "two table styles", "0.72", 1)),
    "table-grid":         (EX / "tables-schemes-demo.pdf", 1, (0.85, 7.6), ("between", "ruled grid", "table 2.", 1)),
    "sidefigure":         (EX / "tables-schemes-demo.pdf", 1, (0.85, 7.6), ("between", "potassium hydrogen", "two table styles", 1, "excl")),
    "gelfigure":          (EX / "gel-demo.pdf", 1, (0.9, 7.4), ("between", "default: beside the prose", "on the left, with the ladder", 1, "excl")),
    "equation":           (EX / "latex-quickstart.pdf", 3, (0.9, 7.4), ("between", "numbered equations", "the reaction", 1, "excl")),
    "ir-single":          (EX / "ir-spectrum-demo.pdf", 1, (0.9, 7.45), ("above", "Figure 1.", 4.3)),
    "ir-compare":         (EX / "ir-spectrum-demo.pdf", 2, (0.9, 7.45), ("above", "Figure 3.", 4.45)),
    "ir-overlay":         (EX / "ir-overlay-demo.pdf", 1, (0.9, 7.45), ("above", "Figure 1.", 4.6)),
    "ir-overlay-three":   (EX / "ir-overlay-demo.pdf", 2, (0.9, 7.45), ("above", "Figure 3.", 4.25)),
    "ir-landscape":       (EX / "ir-spectrum-demo.pdf", 4, (0.75, 11.3), ("above", "Figure 4.", 6.6)),
    "chrom-single":       (EX / "chromatogram-demo.pdf", 1, (0.9, 7.45), ("above", "Figure 1.", 4.3)),
    "chrom-stack":        (EX / "chromatogram-demo.pdf", 3, (0.9, 7.45), ("above", "Figure 3.", 5.75)),
    "plotkind-titration": (EX / "plot-kind-demo.pdf", 1, (0.9, 7.45), ("above", "Figure 1.", 4.1, 0.17)),
    "plotkind-uvvis":     (EX / "plot-kind-demo.pdf", 2, (0.9, 7.45), ("above", "Figure 2.", 4.5, 0.17)),
    "plotkind-visible":   (EX / "plot-kind-demo.pdf", 3, (0.9, 7.45), ("above", "Figure 4.", 4.0)),
    "spectra-ms":         (EX / "spectra-demo.pdf", 1, (0.55, 7.75), ("above", "Figure 1.", 4.15)),
    "spectra-nmr-follow": (EX / "spectra-demo.pdf", 2, (0.55, 7.75), ("above", "Figure 2.", 4.22, 0.17)),
    "spectra-nmr-top":    (EX / "spectra-demo.pdf", 2, (0.55, 7.75), ("above", "Figure 3.", 4.1)),
    "spectra-inset":      (EX / "spectra-demo.pdf", 3, (0.55, 7.75), ("above", "Figure 4.", 5.3, 0.17)),
    "spectra-h1":         (EX / "spectra-demo.pdf", 6, (0.55, 7.75), ("above", "Figure 8.", 5.15, 0.17)),
    "stackpage":          (EX / "stack-page-demo.pdf", 3, (0.7, 7.75), ("above", "Figure 1.", 9.25)),
    "peer-share":         (EX / "peer-share-demo.pdf", 1, (0.5, 11.2), ("above", "Unknown 1", 6.6)),
    "prelab-tables":      (EX / "prelab-demo.pdf", 1, (0.85, 7.6), ("between", "compound", "table 2.", 1)),
    "prelab-steps":       (EX / "prelab-demo.pdf", 1, (0.85, 7.6), ("between", "procedure", "burette reading", 1)),
    "markdown-page":      (EX / "markdown-authoring-demo.pdf", 1, (0.85, 7.95), ("abs", 0.35, 10.95)),
}


def _lines(pdf, page):
    """[(text, y_top_in, y_bottom_in)] for each printed line of a page."""
    out = subprocess.run(
        ["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf), "-"],
        capture_output=True, text=True, check=True).stdout
    import re
    words = [(float(m.group(1)), float(m.group(2)), float(m.group(4)), m.group(5))
             for m in re.finditer(
                 r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" '
                 r'yMax="([\d.]+)">(.*?)</word>', out)]
    words.sort(key=lambda w: (round(w[1] / 3), w[0]))
    lines = []
    for _x, ymin, ymax, t in words:
        if lines and abs(lines[-1][1] - ymin) < 3:
            lines[-1][0].append(t)
            lines[-1][2] = max(lines[-1][2], ymax)
        else:
            lines.append([[t], ymin, ymax])
    return [(" ".join(w).lower(), y0 / 72, y1 / 72) for w, y0, y1 in lines]


def resolve_y(pdf, page, how):
    if how[0] == "abs":
        return how[1], how[2]
    lines = _lines(pdf, page)
    if how[0] == "above":
        hit = [l for l in lines if how[1].lower() in l[0]]
        if not hit:
            sys.exit(f"anchor {how[1]!r} not found on page {page} of {pdf.name}")
        y1 = hit[0][2] + 0.06 + (how[3] if len(how) > 3 else 0)
        return max(y1 - how[2], 1.0), y1       # never up into the page header
    if how[0] == "between":
        start, end, n = how[1], how[2], how[3]
        excl = len(how) > 4 and how[4] == "excl"      # stop ABOVE the end line
        starts = [i for i, l in enumerate(lines) if start.lower() in l[0]]
        if len(starts) < n:
            sys.exit(f"anchor {start!r} (#{n}) not found on page {page} of {pdf.name}")
        i0 = starts[n - 1]
        ends = [l for l in lines[i0 + 1:] if end.lower() in l[0]]
        if not ends:
            sys.exit(f"anchor {end!r} not found after {start!r} in {pdf.name}")
        return lines[i0][1] - 0.03, (ends[0][1] - 0.02 if excl else ends[0][2] + 0.03)
    raise ValueError(how)


_BUILT = {}


def ensure_pdf(pdf: Path) -> Path:
    """The example PDF, or -- if it is not committed -- a copy built in a
    temporary folder (so no stray PDF or aux file is left in examples/tex/;
    the committed way to build them is examples/build.sh)."""
    if pdf.exists():
        return pdf
    if pdf in _BUILT:
        return _BUILT[pdf]
    if (pdf.parent / "report.md").exists():            # a course template (templates/*/): built with pdfmd, not committed
        print(f"  building {pdf.parent.name}/{pdf.name} with pdfmd in a temporary copy ...")
        tmp = Path(tempfile.mkdtemp()) / pdf.parent.name
        shutil.copytree(pdf.parent, tmp, ignore=shutil.ignore_patterns("*.pdf", "backup"))
        subprocess.run(["pdfmd", "report.md", "--no-cache", "--no-backup", "--no-stamp"], cwd=tmp,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        built = tmp / "report.pdf"
        if not built.exists():
            sys.exit(f"build failed: {pdf}")
        _BUILT[pdf] = built
        return built
    src = pdf.parent / "tex" / (pdf.stem + ".tex")
    if not src.exists():
        sys.exit(f"missing source PDF and no .tex to build it from: {pdf}")
    tex = src
    print(f"  building {pdf.name} in a temporary copy ...")
    tmp = Path(tempfile.mkdtemp()) / "tex"
    shutil.copytree(pdf.parent / "tex", tmp, ignore=shutil.ignore_patterns("*.pdf"))
    for _ in range(2):
        subprocess.run(["lualatex", "-interaction=nonstopmode", tex.name],
                       cwd=tmp, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=False)
    built = tmp / pdf.name
    if not built.exists():
        sys.exit(f"build failed: {pdf}")
    _BUILT[pdf] = built
    return built


def crop(pdf, page, box, out):
    """Vector crop: clip the page to `box` (pdftocairo drops everything
    outside it), then trim the page to the result (pdfcrop). Text stays text
    and lines stay lines, so the figure is sharp at any zoom and small."""
    out = Path(out).with_suffix(".pdf")
    x0, y0, x1, y1 = box
    tmp = Path(tempfile.mkdtemp())
    try:
        subprocess.run(
            ["pdftocairo", "-pdf", "-f", str(page), "-l", str(page), "-r", "72",
             "-x", str(round(x0 * 72)), "-y", str(round(y0 * 72)),
             "-W", str(round((x1 - x0) * 72)), "-H", str(round((y1 - y0) * 72)),
             str(pdf), str(tmp / "clip.pdf")], check=True)
        subprocess.run(["pdfcrop", "--margins", "3", str(tmp / "clip.pdf"), str(out)],
                       check=True, stdout=subprocess.DEVNULL)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def compose(tex_body, out, tmpdir):
    """Assemble a multi-part figure from crops with a tiny LaTeX document."""
    (tmpdir / "c.tex").write_text(
        "\\documentclass[border=2pt]{standalone}\n\\usepackage{graphicx}\n"
        "\\usepackage[T1]{fontenc}\\usepackage{helvet}\\renewcommand{\\familydefault}{\\sfdefault}\n"
        "\\usepackage{xcolor}\\begin{document}\n" + tex_body + "\n\\end{document}\n")
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "c.tex"], cwd=tmpdir,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    shutil.copy(tmpdir / "c.pdf", HERE / f"{out}.pdf")


def headings_pair():
    tmp = Path(tempfile.mkdtemp())
    for n in ("headings-house", "headings-latex"):
        shutil.copy(HERE / f"{n}.pdf", tmp / f"{n}.pdf")
    compose("\\begin{tabular}{@{}c@{\\hspace{1.5em}}c@{}}\n"
            "{\\footnotesize\\color{gray}headings=house (default)} & "
            "{\\footnotesize\\color{gray}headings=latex}\\\\[2pt]\n"
            "\\includegraphics[width=0.46\\linewidth]{headings-house} & "
            "\\includegraphics[width=0.46\\linewidth]{headings-latex}\n"
            "\\end{tabular}".replace("0.46\\linewidth", "3.3in"),
            "headings-pair", tmp)
    shutil.rmtree(tmp, ignore_errors=True)


def schemes():
    """Header logo + footer badge for each colour scheme, one row each."""
    tmp = Path(tempfile.mkdtemp())
    rows = []
    for sch in ("black", "gold", "word"):
        (tmp / f"s-{sch}.tex").write_text(
            "\\documentclass[12pt]{article}\n"
            "\\usepackage[a4paper,margin=1in]{geometry}\n"
            f"\\usepackage[orgchem]{{nulabreport}}\\labsetup{{scheme={sch}}}\n"
            "\\begin{document}x\\end{document}\n")
        subprocess.run(["lualatex", "-interaction=nonstopmode", f"s-{sch}.tex"],
                       cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        crop(tmp / f"s-{sch}.pdf", 1, (0.85, 0.4, 3.0, 0.95), tmp / f"h-{sch}")
        crop(tmp / f"s-{sch}.pdf", 1, (2.25, 10.75, 7.45, 11.4), tmp / f"f-{sch}")
        rows.append(sch)
    body = "\\begin{tabular}{@{}l@{\\hspace{1.2em}}c@{\\hspace{1.2em}}c@{}}\n" + "\\\\[6pt]\n".join(
        f"{{\\footnotesize\\color{{gray}}scheme={r}}} & \\includegraphics[height=0.42in]{{h-{r}}} & "
        f"\\includegraphics[height=0.42in]{{f-{r}}}" for r in rows) + "\n\\end{tabular}"
    compose(body, "schemes", tmp)
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    want = sys.argv[1:]
    sel = lambda n: not want or any(w in n for w in want)
    for name, (pdf, page, xr, how) in CROPS.items():
        if sel(name):
            print("crop", name)
            pdf = ensure_pdf(pdf)
            y0, y1 = resolve_y(pdf, page, how)
            crop(pdf, page, (xr[0], y0, xr[1], y1), HERE / name)
    if sel("headings-pair"):
        print("compose headings-pair")
        headings_pair()
    if sel("schemes"):
        print("crop schemes")
        schemes()


if __name__ == "__main__":
    main()
