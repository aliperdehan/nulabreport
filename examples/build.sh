#!/usr/bin/env bash
# =============================================================================
#  examples/build.sh -- build every example, tidy up, and put the PDFs here.
#
#  The sources live in tex/. This script stages them under TMPDIR and copies
#  each finished PDF back here. Build logs and auxiliary files stay in scratch.
#
#      bash build.sh                       # build everything
#      bash build.sh ir-overlay-demo       # just that demo (names without .tex)
#      bash build.sh --list                # what can be built
#      bash build.sh --no-cleanup          # keep the scratch build files
#      bash build.sh --no-move             # keep the PDFs in scratch
#      bash build.sh --no-cleanup --no-move tables-schemes-demo   # debug one
#
#  Engine: lualatex through latexmk (so cross-references and the table of
#  contents settle on their own). The markdown demo goes through pdfmd, never
#  bare pandoc (see CLAUDE.md, "Build a report"): `pdfmd` must be on PATH for the
#  Markdown demos. Needs latexmk and lualatex.
#
#  Exit status is 0 only if every requested build succeeded; a failure prints
#  the end of that build's log and the others still run.
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
ROOT="$(dirname "$HERE")"

CLEANUP=1
MOVE=1
LIST=0
WANT=()

usage() { sed -n '2,22p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

for arg in "$@"; do
  case "$arg" in
    --no-cleanup) CLEANUP=0 ;;
    --no-move)    MOVE=0 ;;
    -l|--list)    LIST=1 ;;
    -h|--help)    usage; exit 0 ;;
    -*)           echo "unknown option: $arg" >&2; usage >&2; exit 2 ;;
    *)            WANT+=("${arg%.tex}") ;;
  esac
done

# --- the jobs ----------------------------------------------------------------
# name | kind | directory under tex/ | source | pdf name to publish
#   latex       latexmk -lualatex source
#   latex-hdr   the headings=latex variant of latex-quickstart (same source,
#               \HEADINGS defined as `latex` on the command line)
#   markdown    pdfmd source.md
#   markdown-on-demand    pdfmd source.md, only when explicitly requested
JOBS=(
  "chemicals-demo|latex|.|chemicals-demo.tex|chemicals-demo"
  "chromatogram-demo|latex|.|chromatogram-demo.tex|chromatogram-demo"
  "ir-spectrum-demo|latex|.|ir-spectrum-demo.tex|ir-spectrum-demo"
  "ir-overlay-demo|latex|.|ir-overlay-demo.tex|ir-overlay-demo"
  "plot-kind-demo|latex|.|plot-kind-demo.tex|plot-kind-demo"
  "stack-page-demo|latex|.|stack-page-demo.tex|stack-page-demo"
  "peer-share-demo|latex|.|peer-share-demo.tex|peer-share-demo"
  "prelab-demo|latex|.|prelab-demo.tex|prelab-demo"
  "tables-schemes-demo|latex|.|tables-schemes-demo.tex|tables-schemes-demo"
  "latex-quickstart|latex|.|latex-quickstart.tex|latex-quickstart"
  "latex-quickstart-latexheadings|latex-hdr|.|latex-quickstart.tex|latex-quickstart-latexheadings"
  "markdown-authoring-demo|markdown|.|markdown-authoring-demo.md|markdown-authoring-demo"
  "split-report-demo|markdown|split-report-demo|report.md|split-report-demo"
  "calibration-session-demo|markdown-on-demand|calibration-session-demo|report.md|calibration-session-demo"
  "tools-walkthrough|latex|tools-walkthrough|irspectrum-demo.tex|tools-walkthrough"
  "digitize-demo|latex|digitize-demo|digitize-demo.tex|digitize-demo"
  "spectra-demo|latex|spectra-demo|spectra-demo.tex|spectra-demo"
  "gel-demo|latex|gel-demo|gel-demo.tex|gel-demo"
)

if [ "$LIST" = 1 ]; then
  for j in "${JOBS[@]}"; do IFS='|' read -r name kind dir src pdf <<<"$j"
    where="tex"; [ "$dir" = . ] || where="tex/$dir"
    printf '  %-34s %-9s %s/%s\n' "$name" "$kind" "$where" "$src"; done
  exit 0
fi

# every requested name must exist
for w in ${WANT[@]+"${WANT[@]}"}; do
  found=0
  for j in "${JOBS[@]}"; do [ "${j%%|*}" = "$w" ] && found=1; done
  [ $found = 1 ] || { echo "no such example: $w (try --list)" >&2; exit 2; }
done
wanted() {
  [ ${#WANT[@]} -eq 0 ] && return 0
  for w in "${WANT[@]}"; do [ "$w" = "$1" ] && return 0; done
  return 1
}

# --- tools -------------------------------------------------------------------
command -v latexmk  >/dev/null || { echo "latexmk not found" >&2; exit 1; }
command -v lualatex >/dev/null || { echo "lualatex not found" >&2; exit 1; }
if command -v pdfmd >/dev/null; then PDFMD=(pdfmd)
else PDFMD=(); fi

TEMP_ROOT="$(cd "${TMPDIR:-/tmp}" && pwd -P)" || exit 1
case "$TEMP_ROOT/" in
  "$ROOT/"*) echo "TMPDIR must be outside the checkout" >&2; exit 1 ;;
esac
WORK="$(mktemp -d "$TEMP_ROOT/nulabreport-examples.XXXXXXXX")" || exit 1
BUILD="$WORK/build"
OUT="$HERE"
if [ "$MOVE" = 0 ]; then OUT="$WORK/pdf"; fi
cleanup() {
  if [ "$CLEANUP" = 1 ]; then
    if [ "$MOVE" = 1 ]; then rm -rf "$WORK"
    else rm -rf "$BUILD"; fi
  fi
}
trap cleanup EXIT
mkdir -p "$BUILD/examples" "$OUT" || exit 1
# Keep the relative links to package/ and between the split-report sources.
cp -PR "$HERE/tex" "$BUILD/examples/" || exit 1
ln -s "$ROOT/package" "$BUILD/package" || exit 1
TEX="$BUILD/examples/tex"

FAILED=()

run() { # run a command quietly, remember the output for a failure report
  "$@" > "$LOG" 2>&1
}

for j in "${JOBS[@]}"; do
  IFS='|' read -r name kind dir src pdf <<<"$j"
  if [ "$kind" = markdown-on-demand ] && [ ${#WANT[@]} -eq 0 ]; then continue; fi
  wanted "$name" || continue
  work="$TEX"; [ "$dir" = . ] || work="$TEX/$dir"
  printf '%-34s ' "$name"
  LOG="$BUILD/$name.log"
  ok=0
  case "$kind" in
    latex)
      ( cd "$work" && run latexmk -lualatex -interaction=nonstopmode -halt-on-error "$src" ) && ok=1
      built="$work/${src%.tex}.pdf" ;;
    latex-hdr)
      ( cd "$work" && run latexmk -lualatex -interaction=nonstopmode -halt-on-error \
          -jobname="$pdf" -usepretex='\def\HEADINGS{latex}' "$src" ) && ok=1
      built="$work/$pdf.pdf" ;;
    markdown|markdown-on-demand)
      if [ ${#PDFMD[@]} -eq 0 ]; then echo "SKIP (pdfmd not found)"; continue; fi
      ( cd "$work" && run "${PDFMD[@]}" --no-backup --no-stamp "$src" ) && ok=1
      built="$work/${src%.md}.pdf" ;;
  esac
  if [ "$ok" = 1 ] && [ -f "$built" ] && cp "$built" "$OUT/$pdf.pdf"; then
    echo "ok  -> $pdf.pdf"
  else
    echo "FAILED"; FAILED+=("$name"); echo "---- end of log ----"; tail -n 25 "$LOG"; echo "--------------------"
  fi
done

if [ "$MOVE" = 0 ]; then echo "PDFs: $OUT"; fi
if [ "$CLEANUP" = 0 ]; then echo "Build files: $BUILD"; fi
echo
if [ ${#FAILED[@]} -eq 0 ]; then echo "All requested examples built."
else echo "Failed: ${FAILED[*]}"; exit 1; fi
