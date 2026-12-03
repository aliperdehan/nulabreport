#!/usr/bin/env bash
# =============================================================================
#  templates/new-report.sh -- start a new report folder from a template.
#
#      bash templates/new-report.sh COURSE [dummy|empty] DEST
#
#      bash templates/new-report.sh CHEM212L dummy ~/Downloads/LR7
#      bash templates/new-report.sh CHEM220L empty ~/Downloads/LR3
#
#  COURSE   CHEM212L (orgchem), CHEM220L (qca), or PHYS161 (phys)
#  dummy    placeholder prose and an example of each construct (the default)
#  empty    the headings only, ready to write into
#  DEST     the new report folder (must not exist, or be empty)
#
#  PHYS161 creates a single kit-based report.md. Use no variant for PHYS161.
#
#  The chemistry templates use the layout for a report in parts:
#
#      DEST/report.md          the scaffold: front matter only
#      DEST/parts/             one file per section, in filename order
#      DEST/metadata/          preamble.tex (yours to edit) and links to the
#                              package's metadata.yaml, nulab.bib,
#                              nulabreport.lua and chemicals.tex
#
#  The links are made here as absolute paths into the package this script
#  lives in, so they work wherever DEST is (a template folder's own links are
#  relative to the template, and break when it is copied by hand). Nothing is
#  ever copied from the package: edits to the shared files stay shared.
#  Then:  cd DEST && pdfmd report
# =============================================================================
set -euo pipefail

# Git Bash and Cygwin: `ln -s` would quietly make COPIES there (no symlink privilege), and the report would then keep
# stale copies of the shared files without a word.
case "$(uname -s)" in
  MSYS*|MINGW*|CYGWIN*)
    echo "This is Windows: this script would copy the shared files instead of linking them, and a copy goes stale. Start a report by hand as the manual says (\"A new report folder\", with mklink, which needs Developer Mode), or work in WSL." >&2
    exit 1 ;;
esac

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PKG="$(cd "$HERE/.." && pwd)"

usage() { sed -n '2,29p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
[ $# -ge 2 ] || { usage; exit 2; }
COURSE="$1"; shift
VARIANT=""
case "$1" in dummy|empty) VARIANT="$1"; shift ;; esac
[ $# -eq 1 ] || { usage; exit 2; }
DEST="$1"

if [ -e "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  echo "$DEST exists and is not empty; refusing to write into it" >&2; exit 1
fi

if [ "$COURSE" = PHYS161 ]; then
  [ -z "$VARIANT" ] || { echo "PHYS161 has one template. Use PHYS161 DEST." >&2; exit 2; }
  mkdir -p "$DEST"
  cp "$HERE/PHYS161/report.md" "$DEST/report.md"
  echo "created $DEST from PHYS161"
  echo "next:  cd \"$DEST\" && pdfmd report.md"
  exit 0
fi
VARIANT=${VARIANT:-dummy}
SRC="$HERE/$COURSE/parts-$VARIANT"
[ -d "$SRC" ] || { echo "no such template: $COURSE/parts-$VARIANT (have: CHEM212L, CHEM220L, PHYS161)" >&2; exit 2; }

mkdir -p "$DEST/parts" "$DEST/metadata"
cp "$SRC/report.md" "$DEST/report.md"
cp "$SRC"/parts/*.md "$DEST/parts/"
cp "$SRC/metadata/preamble.tex" "$DEST/metadata/preamble.tex"
for f in metadata.yaml nulabreport.lua; do
  ln -s "$PKG/package/metadata/$f" "$DEST/metadata/$f"
done
for f in nulab.bib chemicals.tex; do
  ln -s "$PKG/package/library/$f" "$DEST/metadata/$f"
done

echo "created $DEST from $COURSE/parts-$VARIANT"
for part in "$DEST"/parts/*.md; do
  printf '    parts/%s\n' "${part##*/}"
done
echo "next:  cd \"$DEST\" && pdfmd report         (pdfmd report#introduction for one part)"
