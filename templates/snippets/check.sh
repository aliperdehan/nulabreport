#!/usr/bin/env bash
# =============================================================================
#  templates/snippets/check.sh -- build every snippet in this folder.
#
#      bash templates/snippets/check.sh [KEEP_DIR]
#
#  Makes a throwaway report (the CHEM212L template, so the layout is the real
#  one), turns each NN-*.md snippet into one part of it, supplies the data
#  files the snippets name (the package's own example data, under the paths a
#  real report uses: ir/plain/, gc/, titration/, photos/, tlc/contour/, tex/,
#  csv/calibration/),
#  and builds the whole thing with pdfmd. Exit status 0 only if it builds and
#  no reference is left undefined. Pass a directory to keep the result there.
#  SNIPPETS_NO_BUILD=1 stops after assembling the folder (smoke-test.sh's plot
#  cache check builds it itself, so the snippets are built once there).
# =============================================================================
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PKG="$(cd "$HERE/../.." && pwd)"
if command -v pdfmd >/dev/null; then PDFMD=(pdfmd)
else echo "pdfmd not found" >&2; exit 2; fi

W="${1:-$(mktemp -d)}"
rm -rf "$W"; mkdir -p "$W"
bash "$PKG/templates/new-report.sh" CHEM212L empty "$W/r" > /dev/null
R="$W/r"; rm -f "$R"/parts/*.md
n=10
for f in "$HERE"/[0-9][0-9]-*.md; do
  name="$(basename "$f" .md)"
  { printf '# %s\n\n' "$name"; cat "$f"; printf '\n'; } > "$R/parts/$n-$name.md"
  n=$((n + 10))
done
printf '# Appendix\n\nThe moved snippet needs an Appendix to land in.\n' > "$R/parts/980-appendix.md"
printf '# References\n\n::: {#refs}\n:::\n' > "$R/parts/990-references.md"
E="$PKG/examples/tex"
mkdir -p "$R"/{ir/plain,gc,titration,photos,tlc/contour,tex}
cp "$E/ch1_plain.csv"      "$R/ir/plain/product_plain.csv"
cp "$E/resgent_plain.csv"  "$R/ir/plain/reagent_plain.csv"
cp "$E/gc/group1_plain.csv" "$R/gc/"
cp "$E/titration_demo.csv" "$R/titration/titration.csv"
cp "$PKG/package/assets/nu-logo.png" "$R/photos/plate.png"
for i in 1 2 3; do cp "$PKG/package/assets/nu-logo.png" "$R/tlc/contour/plate-${i}_contour.png"; done
cp "$HERE/tex/scheme-example.tex" "$R/tex/"
cp "$E/calibration-session-demo/calibration_run.tex" "$R/"
cp -R "$E/calibration-session-demo/csv" "$R/"
# \cref targets the snippets use and a part cannot supply on its own
if [ -n "${SNIPPETS_NO_BUILD:-}" ]; then echo "assembled $(ls "$HERE"/[0-9][0-9]-*.md | wc -l | tr -d ' ') snippets in $R (not built)"; exit 0; fi
( cd "$R" && "${PDFMD[@]}" report > build.log 2>&1 ) || { echo "BUILD FAILED"; tail -15 "$R/build.log"; exit 1; }
if command -v pdftotext >/dev/null && pdftotext "$R/report.pdf" - | grep -q '??'; then
  echo "an undefined reference is left in the snippets' build:"; pdftotext "$R/report.pdf" - | grep -n '??' | head; exit 1
fi
echo "all $(ls "$HERE"/[0-9][0-9]-*.md | wc -l | tr -d ' ') snippets build ($R/report.pdf, $(pdfinfo "$R/report.pdf" 2>/dev/null | awk '/Pages/{print $2}') pages)"
