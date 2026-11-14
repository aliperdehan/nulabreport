#!/usr/bin/env bash
# =============================================================================
#  examples/build.sh -- build every example, tidy up, and put the PDFs here.
#
#  The sources live in tex/ (the .tex files, the markdown demo, the CSVs, the
#  tools-walkthrough). This script runs each build THERE, deletes the
#  auxiliary files it leaves behind, and moves each finished PDF up to this
#  folder, so examples/ holds only the PDFs, the README, tex/ and this script.
#
#      bash build.sh                       # build everything
#      bash build.sh ir-overlay-demo       # just that demo (names without .tex)
#      bash build.sh --list                # what can be built
#      bash build.sh --no-cleanup          # keep .aux/.log/...
#      bash build.sh --no-move             # leave the PDFs in tex/
#      bash build.sh --no-cleanup --no-move tables-schemes-demo   # debug one
#
#  Engine: lualatex through latexmk (so cross-references and the table of
#  contents settle on their own). The markdown demo goes through pdfmd, never
#  bare pandoc (CLAUDE.md sec. 5): `pdfmd` if it is on PATH, otherwise
#  python3 ~/dev/python-projects/pdfmd.py. Needs latexmk and lualatex.
#
#  Exit status is 0 only if every requested build succeeded; a failure prints
#  the end of that build's log and the others still run.
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEX="$HERE/tex"

CLEANUP=1
MOVE=1
LIST=0
WANT=()

usage() { sed -n '2,24p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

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
elif [ -f "$HOME/dev/python-projects/pdfmd.py" ]; then PDFMD=(python3 "$HOME/dev/python-projects/pdfmd.py")
else PDFMD=(); fi

# pdfmd runs with --no-backup --no-stamp: it writes no snapshot of the .md and no
# stamp history (.backups/, one per folder of a report in parts). Since pdfmd named
# that folder .backups, the cleanup below (written for its old backup/) missed it, and
# a rebuild left four of them inside the package folder, on TeX's search path
# (v1.31.39). The PDF is the same either way (compared page by page). The old
# backup/ is still removed afterwards if THIS run created it, for an older pdfmd.
BACKUP_PREEXISTED=0
[ -d "$TEX/backup" ] && BACKUP_PREEXISTED=1

FAILED=()
LOG="$(mktemp)"; trap 'rm -f "$LOG"' EXIT

run() { # run a command quietly, remember the output for a failure report
  "$@" > "$LOG" 2>&1
}

tidy() { # auxiliary files of one directory (not PDFs)
  local d="$1"
  ( cd "$d" && latexmk -c -quiet >/dev/null 2>&1
    rm -f ./*.aux ./*.log ./*.out ./*.toc ./*.fls ./*.fdb_latexmk ./*.synctex.gz \
          ./*.bbl ./*.blg ./*.run.xml ./*.bcf ./*.lof ./*.lot ./*.nav ./*.snm ./*.vrb )
}

for j in "${JOBS[@]}"; do
  IFS='|' read -r name kind dir src pdf <<<"$j"
  wanted "$name" || continue
  work="$TEX"; [ "$dir" = . ] || work="$TEX/$dir"
  printf '%-34s ' "$name"
  ok=0
  case "$kind" in
    latex)
      ( cd "$work" && run latexmk -lualatex -interaction=nonstopmode -halt-on-error "$src" ) && ok=1
      built="$work/${src%.tex}.pdf" ;;
    latex-hdr)
      ( cd "$work" && run latexmk -lualatex -interaction=nonstopmode -halt-on-error \
          -jobname="$pdf" -usepretex='\def\HEADINGS{latex}' "$src" ) && ok=1
      built="$work/$pdf.pdf" ;;
    markdown)
      if [ ${#PDFMD[@]} -eq 0 ]; then echo "SKIP (pdfmd not found)"; continue; fi
      ( cd "$work" && run "${PDFMD[@]}" --no-backup --no-stamp "$src" ) && ok=1
      built="$work/${src%.md}.pdf" ;;
  esac
  if [ $ok = 1 ] && [ -f "$built" ]; then
    if [ $MOVE = 1 ]; then mv -f "$built" "$HERE/$pdf.pdf"; echo "ok  -> $pdf.pdf"
    else echo "ok  (left in ${built#"$HERE"/})"; fi
  else
    echo "FAILED"; FAILED+=("$name"); echo "---- end of log ----"; tail -n 25 "$LOG"; echo "--------------------"
  fi
  [ $CLEANUP = 1 ] && tidy "$work"
done

if [ $CLEANUP = 1 ]; then
  [ $BACKUP_PREEXISTED = 0 ] && rm -rf "$TEX/backup"
  rm -rf "$TEX/__pycache__"
fi

echo
if [ ${#FAILED[@]} -eq 0 ]; then echo "All requested examples built."
else echo "Failed: ${FAILED[*]}"; exit 1; fi
