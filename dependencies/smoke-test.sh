#!/usr/bin/env bash
# =============================================================================
#  nulabreport — smoke test
#
#  Builds LR_sample.md with all three engines and checks the things that have
#  actually broken before. Run it after setup-sandbox.sh, and again after ANY
#  change to nulabreport.sty or nulabreport.lua.
#
#      bash dependencies/smoke-test.sh
#
#  Exit status is 0 only if every check passes.
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
FAILED=0
pass() { printf '  ok   %s\n' "$1"; }
fail() { printf '  FAIL %s\n' "$1"; FAILED=1; }

cd "$WORK"
cp "$HERE"/{nulabreport.sty,nulabreport.lua,nu-labreport.csl,chemicals.tex,nulab.bib,metadata.yaml,preamble.tex} .
cp "$HERE"/dependencies/LR_sample.md .
# every logo variant, whichever the scheme selects
cp "$HERE"/assets/nu-logo*.pdf "$HERE"/assets/nu-logo*.png . 2>/dev/null

# The sandbox almost certainly lacks STIX Two; fall back so the test is about
# the style, not about fonts. The author's machine keeps STIX Two Text/Math.
sed -i 's/^mainfont:.*/mainfont: "TeX Gyre Termes"/' metadata.yaml
if ! fc-list 2>/dev/null | grep -qi "STIX Two Math"; then
  printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> preamble.tex
fi

# pdfmd normally generates this from the front matter's experiment:/group: keys.
printf '\\renewcommand{\\LabExperiment}{9}\n\\renewcommand{\\LabGroup}{1}\n' > hdr.tex

echo "== build =="
for engine in lualatex xelatex pdflatex; do
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=preamble.tex --include-in-header=hdr.tex \
       --pdf-engine="$engine" -o "out-$engine.pdf" > "err-$engine.txt" 2>&1
  then pass "$engine builds"
  else fail "$engine builds"; sed -n '1,12p' "err-$engine.txt"; fi
done

[ -f out-lualatex.pdf ] || { echo; echo "No PDF to check."; exit 1; }

echo
echo "== layouts and numbering =="
for opt in "form" "titlepage" "form,secnum"; do
  case "$opt" in
    form)          printf '\\usepackage[orgchem,form]{nulabreport}\n\\input{chemicals}\n' > p-opt.tex ;;
    titlepage)     printf '\\usepackage[orgchem,titlepage]{nulabreport}\n\\input{chemicals}\n\\renewcommand{\\LabCourse}{Organic Chemistry II}\n\\renewcommand{\\LabInstructor}{A. One, B. Two}\n\\renewcommand{\\LabPerformed}{1 January}\n' > p-opt.tex ;;
    form,secnum)   printf '\\usepackage[orgchem,form]{nulabreport}\n\\labsetup{secnumbers=arabic}\n\\input{chemicals}\n' > p-opt.tex ;;
  esac
  if ! fc-list 2>/dev/null | grep -qi "STIX Two Math"; then
    printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> p-opt.tex
  fi
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=p-opt.tex --include-in-header=hdr.tex \
       --pdf-engine=xelatex -o "opt.pdf" > /dev/null 2>&1
  then pass "$opt builds"
  else fail "$opt builds"; fi
done

echo
echo "== colour schemes =="
for scheme in black gold word; do
  cp preamble.tex p-scheme.tex
  printf '\\labsetup{scheme=%s}\n' "$scheme" >> p-scheme.tex
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=p-scheme.tex --include-in-header=hdr.tex \
       --pdf-engine=lualatex -o "sch-$scheme.pdf" > /dev/null 2>&1
  then pass "scheme=$scheme builds"
  else fail "scheme=$scheme builds"; fi
done

echo
echo "== check =="
python3 - <<'PY'
import sys, warnings, subprocess
warnings.filterwarnings("ignore")
import pypdf
from PIL import Image
import numpy as np

bad = []
def pass_(m): print(f"  ok   {m}")
def fail_(m): print(f"  FAIL {m}"); bad.append(m)

r = pypdf.PdfReader("out-lualatex.pdf")
shapes = ["L" if p.mediabox.width > p.mediabox.height else "P" for p in r.pages]

# A true landscape page: physically wider, and NO /Rotate — pdflscape would
# instead leave a portrait box with /Rotate 90 and turn the logo sideways.
if "L" in shapes: pass_(f"landscape page present ({''.join(shapes)})")
else: fail_(f"no landscape page ({''.join(shapes)})")
if all(p.get("/Rotate") in (None, 0) for p in r.pages):
    pass_("no page carries a /Rotate flag")
else:
    fail_("a page is rotated rather than truly landscape")

# All three engines must agree on pagination.
for e in ("xelatex", "pdflatex"):
    try:
        s = ["L" if p.mediabox.width > p.mediabox.height else "P"
             for p in pypdf.PdfReader(f"out-{e}.pdf").pages]
        pass_(f"{e} matches lualatex pagination") if s == shapes else \
            fail_(f"{e} pagination {s} != lualatex {shapes}")
    except Exception as ex:
        fail_(f"{e} unreadable: {ex}")

text = subprocess.run(["pdftotext", "-layout", "out-lualatex.pdf", "-"],
                      capture_output=True, text=True).stdout

checks = [
    ("title block reads the experiment number", "Experiment No." in text and "N/A" not in text.split("Title of Experiment")[0]),
    ("footer strapline present",                "Department of Chemistry" in text),
    ("compound library resolved",               "1-Methylcyclo" in text and "?? unknown chemical" not in text),
    ("citations rendered, not literal",         "[@palleros2000]" not in text),
    ("bibliography generated",                  "Palleros" in text and "Wiley" in text),
    ("section numerals present",                "I." in text and "REFERENCES" in text.upper()),
]
for name, ok in checks:
    pass_(name) if ok else fail_(name)

# Footer geometry, measured the same way the style's constants were derived.
# Reference: badge 0.43 in wide, bottom 0.49 in above the page edge. The
# original .dotx measurement was 0.6833 in; \LabFootBottom was deliberately
# reset to 0.49 in (== \LabHeaderTop) at the author's explicit request while
# finalising LR1-2 (2026-09-08) — a visual-balance choice trading a slightly
# wider x-vs-y margin asymmetry for a page that reads as vertically centred
# and a footnote area with real clearance (nulabreport.sty \S2, CHANGELOG
# v1.7.x). This assertion tracks that deliberate value, not the .dotx one.
# Detected by SHAPE, not colour — the badge is the only solid filled block in
# the footer band, so its columns carry a tall unbroken run of non-white pixels
# where text columns do not. That keeps the check valid for every colour scheme.
subprocess.run(["pdftoppm", "-r", "300", "-png", "-f", "1", "-l", "1",
                "out-lualatex.pdf", "pg"], check=True)
import glob
img = sorted(glob.glob("pg-*.png"))[0]
a = np.array(Image.open(img).convert("RGB")); H, W, _ = a.shape
# Only the footer band — above this the body text has columns dense enough to
# be mistaken for a filled block.
off = int(10.25 * 300)
sub = a[off:]
nonwhite = (sub < 240).any(axis=2)
def longest_run(colmask):
    best = run = 0
    for v in colmask:
        run = run + 1 if v else 0
        if run > best: best = run
    return best
runs = np.array([longest_run(nonwhite[:, x]) for x in range(W)])
solid = np.where((runs > 60) & (np.arange(W) > 6.4*300))[0]
if len(solid) == 0:
    fail_("page badge not found in the footer")
else:
    x0, x1 = solid.min(), solid.max()
    rows = np.where(nonwhite[:, x0:x1+1].all(axis=1))[0]
    wid = (x1 - x0 + 1) / 300
    gap = (H - 1 - (rows.max() + off)) / 300
    pass_(f"badge width {wid:.3f} in (want 0.430)") if abs(wid-0.43) < 0.02 else \
        fail_(f"badge width {wid:.3f} in, expected 0.430")
    pass_(f"footer sits {gap:.3f} in above the page edge (want 0.490)") if abs(gap-0.490) < 0.02 else \
        fail_(f"footer {gap:.3f} in above the page edge, expected 0.490")
    # the logo must land where the original raster did, whatever variant is used
    top = (a[:int(0.95*300)] < 245).any(axis=2)
    ly, lx = np.where(top)
    ref = dict(x0=1.0000, x1=2.6400, y0=0.4900, y1=0.8633)
    got = dict(x0=lx.min()/300, x1=lx.max()/300, y0=ly.min()/300, y1=ly.max()/300)
    off_by = max(abs(got[k]-ref[k]) for k in ref)
    pass_(f"logo matches the reference footprint (max {off_by:.4f} in off)") if off_by < 0.02 else \
        fail_(f"logo footprint off by {off_by:.4f} in: {got}")

sys.exit(1 if bad else 0)
PY
PYSTATUS=$?

echo
if [ $FAILED -eq 0 ] && [ $PYSTATUS -eq 0 ]; then
  echo "All checks passed."
  exit 0
else
  echo "Something failed — see above. The working directory was $WORK (now removed);"
  echo "re-run with 'trap - EXIT' commented in to keep it for inspection."
  exit 1
fi
