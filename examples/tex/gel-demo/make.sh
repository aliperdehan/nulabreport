#!/usr/bin/env bash
# make.sh -- regenerate the gel demo's inputs: two SYNTHETIC gel photos (make_gel.py; the second one
# mirrored, ladder in the last lane), each run through tools/gel_tool.py in a temporary folder. Only what
# gel-demo.tex reads is copied back: left/ and right/ get gel.png, gel_labels.csv, calibration.csv and
# estimates.csv. Nothing else is written here (TeX searches this package folder, so no scratch files).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tool="$here/../../../tools/gel_tool.py"
tmp="$(mktemp -d)"
for side in left right; do
  mkdir "$tmp/$side"
  if [ "$side" = right ]; then mirror=(--mirror); else mirror=(); fi
  python3 "$here/make_gel.py" "$tmp/$side/photo.jpg" "${mirror[@]}"
  cp "$here/gel-$side.json" "$tmp/$side/gel.json"
  python3 "$tool" all "$tmp/$side/gel.json" > "$tmp/$side/run.log"
  mkdir -p "$here/$side"
  cp "$tmp/$side/gel.png" "$tmp/$side/gel_labels.csv" "$tmp/$side/calibration.csv" "$tmp/$side/estimates.csv" "$here/$side/"
  echo "$side: planted $(python3 "$here/make_gel.py" --planted "${mirror[@]}")"
  sed -n '/sample bands/,/figure:/p' "$tmp/$side/run.log"
done
echo "intermediate files (photos, check.png) left in $tmp"
