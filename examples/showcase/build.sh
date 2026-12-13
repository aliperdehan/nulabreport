#!/usr/bin/env bash
# Build the showcase PDFs. The sources are staged in a temporary folder, so no
# pdfmd or TeX auxiliary file is written into the checkout (a stray .aux, .sty
# or .tex under the checkout shadows real files for every LaTeX build).
#
#   bash build.sh            build all nine
#   bash build.sh qca slides build the named ones (names without .md)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
names=("$@")
[ "${#names[@]}" -gt 0 ] || names=(orgchem qca qca-plain genchem biochem phys phys-word prelab slides)

temp_parent="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
stage="$(mktemp -d "$temp_parent/nulabreport-showcase.XXXXXXXX")"
trap 'rm -r "$stage"' EXIT
cp -R "$here"/. "$stage"/

status=0
for name in "${names[@]}"; do
  if (cd "$stage" && PDFMD_NO_PROMPT=1 pdfmd --no-cache --no-attach-source "$name.md"); then
    cp "$stage/$name.pdf" "$here/$name.pdf"
  else
    echo "FAILED: $name" >&2
    status=1
  fi
done
exit "$status"
