#!/usr/bin/env bash
# =============================================================================
#  templates/new-report.sh -- start a new report folder from a template.
#
#      bash templates/new-report.sh COURSE [dummy|empty] DEST
#
#      bash templates/new-report.sh CHEM212L dummy ~/Downloads/LR7
#      bash templates/new-report.sh CHEM220L empty ~/Downloads/LR3
#
#  COURSE   CHEM212L (orgchem) or CHEM220L (qca)
#  dummy    placeholder prose and an example of each construct (the default)
#  empty    the headings only, ready to write into
#  DEST     the new report folder (must not exist, or be empty)
#
#  What you get is the layout the package expects of a report in parts:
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
VARIANT=dummy
case "$1" in dummy|empty) VARIANT="$1"; shift ;; esac
[ $# -eq 1 ] || { usage; exit 2; }
DEST="$1"

SRC="$HERE/$COURSE/parts-$VARIANT"
[ -d "$SRC" ] || { echo "no such template: $COURSE/parts-$VARIANT (have: $(cd "$HERE" && ls -d */parts-* | tr '\n' ' '))" >&2; exit 2; }
if [ -e "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  echo "$DEST exists and is not empty; refusing to write into it" >&2; exit 1
fi

mkdir -p "$DEST/parts" "$DEST/metadata"
cp "$SRC/report.md" "$DEST/report.md"
cp "$SRC"/parts/*.md "$DEST/parts/"
cp "$SRC/metadata/preamble.tex" "$DEST/metadata/preamble.tex"
for f in metadata.yaml nulab.bib nulabreport.lua chemicals.tex; do
  ln -s "$PKG/$f" "$DEST/metadata/$f"
done

echo "created $DEST from $COURSE/parts-$VARIANT"
ls -1 "$DEST/parts" | sed 's/^/    parts\//'
echo "next:  cd \"$DEST\" && pdfmd report         (pdfmd report#introduction for one part)"
