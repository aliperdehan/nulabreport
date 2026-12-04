#!/usr/bin/env python3
"""make-irspec-excerpt.py -- cut irspec's fallback style file out of nulabreport.sty.

    python3 tests/make-irspec-excerpt.py [--out PATH] [--check PATH]

irspec (the public IR-spectra tool, ~/dev/py/irspec) builds standalone spectrum
PDFs with the real nulabreport.sty when it is installed, and with the file this
script writes, irspec-ir.sty, when it is not. The file is never edited by hand:
it is the regions of nulabreport.sty between

    % >>> irspec-excerpt:NAME
    ...
    % <<< irspec-excerpt:NAME

markers, in the order REGIONS below gives, behind a short header and a few
RequirePackage lines. Edit the .sty at the marker, regenerate, commit both.

The nine regions are what `\\irspectrum` (and the whole of section 15, plot
kinds, stacks, overlays, the plot cache) needs from outside itself, found by
compiling, not by searching (2026-10-15): a candidate excerpt was built from
line ranges and extended for each "undefined control sequence" until the
phenacetin-crude figure of LR7 built, then diffed against the full package:
0 differing pixels at 100 dpi (STIX Two, same preamble). They are:

    nugold               the one colour section 15 takes from the style
    labsetup             \\labsetup itself (one line)
    landscape            the physical page-register swap (section 6)
    captionskip-*        the \\LabCaptionSkip length and its default
    labifset             \\LabIfSet (expl3 one-liner, loaded under ExplSyntaxOn)
    bare-captions        captions=bare, \\Lab@figcaption, \\LabCaptionBegin/End
    ir-spectra           section 15 itself
    plot-cache           section 15b (inert unless pdfmd defines \\LabPlotCacheDir)

Not in the excerpt: page furniture (logo, footer badge), headings, title block,
tables, chemicals, citations. `\\labsetup{furniture=...}` is accepted and ignored
(there is none); `captions=` works; any other key is an error, on purpose: a
document that needs more should use the full package.

--check PATH regenerates in memory and compares with the file at PATH (exit 1
and a diff summary when they differ): the guard against the excerpt drifting
behind nulabreport.sty.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STY = HERE.parent / "package/nulabreport.sty"
DEFAULT_OUT = Path.home() / "dev/py/irspec/src/irspec/data/irspec-ir.sty"

# (marker name, text to emit before the region, text to emit after it)
REGIONS = [
    ("nugold", "", ""),
    ("labsetup", "", ""),
    ("landscape", "", ""),
    ("captionskip-length", "", ""),
    ("captionskip-default", "", ""),
    ("labifset", "\\ExplSyntaxOn\n", "\\ExplSyntaxOff\n"),
    ("bare-captions", "", ""),
    ("ir-spectra", "", ""),
    ("plot-cache", "", ""),
]

# Between `labsetup' and the other regions: the excerpt has no page furniture,
# so the key exists only so that a document written for the full package
# (\labsetup{furniture=false, captions=bare}) loads here unchanged. And
# \LabEndWrap, which section 15's [H] placement calls (v1.31.39) so a plot starts
# below a side figure still hanging: the excerpt has no side figures, so it is empty.
SHIM_AFTER_LABSETUP = (
    "\\define@key{labsetup}{furniture}{}%  no furniture in this excerpt: accepted, ignored\n"
    "\\providecommand{\\LabEndWrap}{}%  no side figures in this excerpt, so no wrap to end\n"
)

PACKAGES = ["keyval", "xcolor", "etoolbox", "graphicx", "caption", "eso-pic"]


def read_regions(lines):
    out = {}
    handover_lines = {
        r"\csname @gobble\endcsname{% Legacy plot code",
        "} % End legacy plot code",
        r"\makeatletter % Chemistry scheme cache",
    }
    for name, _, _ in REGIONS:
        start = [i for i, l in enumerate(lines) if l.strip() == f"% >>> irspec-excerpt:{name}"]
        end = [i for i, l in enumerate(lines) if l.strip() == f"% <<< irspec-excerpt:{name}"]
        if len(start) != 1 or len(end) != 1:
            sys.exit(f"marker {name!r}: found {len(start)} start / {len(end)} end markers "
                     f"in {STY.name}, need exactly one of each")
        if end[0] <= start[0] + 1:
            sys.exit(f"marker {name!r}: end marker is not after a non-empty region")
        out[name] = "\n".join(line for line in lines[start[0] + 1:end[0]]
                              if line not in handover_lines).strip("\n")
    return out


def build():
    text = STY.read_text(encoding="utf-8")
    lines = text.split("\n")
    m = re.search(r"\\ProvidesPackage\{nulabreport\}\[(\d{4}/\d\d/\d\d) (v\S+)", text)
    if not m:
        sys.exit("cannot read the version from \\ProvidesPackage in nulabreport.sty")
    date, version = m.groups()
    regions = read_regions(lines)
    digest = hashlib.sha256("\n".join(regions[n] for n, _, _ in REGIONS).encode()).hexdigest()[:12]

    # Keep the generated provenance line stable until the excerpt is retired.
    out = [
        "% =============================================================================",
        "% irspec-ir.sty -- GENERATED, do not edit.",
        f"% An excerpt of nulabreport.sty {version} ({date}): the figure macros",
        "% \\irspectrum, \\irspectrumstack, \\irspectrumoverlay, \\irspectrumcompare,",
        "% \\irspectrumpage, \\labplot and friends, cut out at the `irspec-excerpt'",
        "% markers by nulabreport's dependencies/make-irspec-excerpt.py.",
        f"% Content sha256 prefix {digest}.",
        "%",
        "% THE FULL PACKAGE IS THE REFERENCE. This excerpt may lag behind it and may",
        "% not render identically. When nulabreport.sty is installed, prefer it:",
        "%     \\usepackage{nulabreport}",
        "%     \\labsetup{furniture=false, captions=bare}",
        "% Supported \\labsetup keys here: furniture (ignored), captions.",
        "% =============================================================================",
        "\\NeedsTeXFormat{LaTeX2e}",
        f"\\ProvidesPackage{{irspec-ir}}[{date} excerpt of nulabreport {version}]",
        f"\\PackageInfo{{irspec-ir}}{{Using the bundled excerpt of nulabreport {version}, "
        "not the full package}",
    ]
    out += [f"\\RequirePackage{{{p}}}" for p in PACKAGES]
    out.append("\\makeatletter")
    for name, before, after in REGIONS:
        out.append(f"% --- {name}")
        if before:
            out.append(before.rstrip("\n"))
        out.append(regions[name])
        if after:
            out.append(after.rstrip("\n"))
        if name == "labsetup":
            out.append(SHIM_AFTER_LABSETUP.rstrip("\n"))
    out.append("\\makeatother")
    out.append("\\endinput")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", type=Path, metavar="PATH",
                    help="compare a regeneration with PATH instead of writing")
    a = ap.parse_args()
    new = build()
    if a.check:
        if not a.check.exists():
            sys.exit(f"{a.check}: no such file")
        old = a.check.read_text(encoding="utf-8")
        if old == new:
            print(f"up to date: {a.check}")
            return
        import difflib
        d = list(difflib.unified_diff(old.split("\n"), new.split("\n"), "committed", "regenerated", lineterm="", n=0))
        print("\n".join(d[:40]))
        sys.exit(f"{a.check} is out of date ({len(d)} diff lines); rerun without --check")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(new, encoding="utf-8")
    print(f"wrote {a.out} ({new.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
