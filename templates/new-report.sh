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
#  Chemistry reports contain report.md and parts/. The kit supplies the
#  preamble and shared resources. The script searches from DEST through the
#  first folder containing .git, or through the filesystem root, for
#  .pdfmd/config.yaml. Without one it writes the kit config and shared
#  metadata into DEST/.pdfmd.
#
#  Then:  cd DEST && pdfmd report.md
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() { sed -n '2,23p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
[ $# -ge 2 ] || { usage; exit 2; }
COURSE="$1"; shift
VARIANT=""
case "${1:-}" in dummy|empty) VARIANT="$1"; shift ;; esac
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
case "$COURSE" in
  CHEM212L) MODE=orgchem ;;
  CHEM220L) MODE=qca ;;
  *) echo "no such template: $COURSE (have: CHEM212L, CHEM220L, PHYS161)" >&2; exit 2 ;;
esac
SRC="$HERE/$COURSE/parts-$VARIANT"
[ -d "$SRC" ] || { echo "no such template: $COURSE/parts-$VARIANT" >&2; exit 2; }

mkdir -p "$DEST/parts"
ANCESTOR="$(cd "$DEST" && pwd -P)"
while :; do
  if [ -f "$ANCESTOR/.pdfmd/config.yaml" ]; then
    printf 'Using kit settings from %s/.pdfmd/config.yaml.\n' "$ANCESTOR"
    break
  fi
  if [ -e "$ANCESTOR/.git" ] || [ -L "$ANCESTOR/.git" ] || [ "$ANCESTOR" = / ]; then
    printf 'No .pdfmd/config.yaml found through %s. Writing settings in %s/.pdfmd.\n' "$ANCESTOR" "$DEST"
    mkdir "$DEST/.pdfmd"
    printf 'options:\n  kit: nulabreport:%s\n' "$MODE" > "$DEST/.pdfmd/config.yaml"
    awk '
      NR == 1 { next }
      /^---$/ { exit }
      /^(author|instructor):/ { shared = 1; print; next }
      /^[^[:space:]]/ { shared = 0 }
      shared { print }
    ' "$SRC/report.md" > "$DEST/.pdfmd/metadata.yaml"
    if [ "$MODE" = qca ]; then
      cat >> "$DEST/.pdfmd/metadata.yaml" <<'YAML'
header-includes: ['\LabScheme{word}', '\labsetup{tableskip=1pt, captionskip=1pt}']
YAML
    fi
    break
  fi
  ANCESTOR="$(dirname "$ANCESTOR")"
done

# The existing template sources keep their legacy layout until the template move.
awk '
  NR == 1 { front = 1; print; next }
  /^---$/ { front = 0 }
  front && /^(author|instructor):/ { shared = 1; next }
  front && /^[^[:space:]]/ { shared = 0 }
  front && shared { next }
  /written relative to THIS folder, as in a single-file report\. The shared/ {
    sub(/ The shared$/, "")
    print; getline; getline; next
  }
  { print }
' "$SRC/report.md" > "$DEST/report.md"
cp "$SRC"/parts/*.md "$DEST/parts/"

echo "created $DEST from $COURSE/parts-$VARIANT"
for part in "$DEST"/parts/*.md; do
  printf '    parts/%s\n' "${part##*/}"
done
echo "next:  cd \"$DEST\" && pdfmd report         (pdfmd report#introduction for one part)"
