#!/usr/bin/env bash
# Build the manual in scratch and publish only the finished PDF.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ROOT="$(dirname "$HERE")"
TEMP_ROOT="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
case "$TEMP_ROOT/" in
  "$ROOT/"*) echo "TMPDIR must be outside the checkout" >&2; exit 1 ;;
esac
WORK="$(mktemp -d "$TEMP_ROOT/nulabreport-manual.XXXXXXXX")"
trap 'rm -rf "$WORK"' EXIT

cp "$HERE/nulabreport-manual.tex" "$WORK/"
cp -PR "$HERE/figures" "$WORK/"
(
  cd "$WORK"
  latexmk -lualatex -interaction=nonstopmode -halt-on-error nulabreport-manual.tex
)
cp "$WORK/nulabreport-manual.pdf" "$HERE/"
