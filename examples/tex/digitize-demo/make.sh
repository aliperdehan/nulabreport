#!/usr/bin/env bash
# Regenerates img/, then csv/, plain/ and check/ with irspec digitize.
# Run from this folder:  bash make.sh      (then build digitize-demo.tex)
# The input pictures are SYNTHETIC: make-images.py draws them (made-up bands, seeded
# noise, no measured or copied data), so the demo can be shared freely.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
python3 make-images.py
mkdir -p csv plain check

run() {  # NAME IMAGE LAYOUT-FLAGS... -- CHECK-PEAKS
  local name=$1 img=$2; shift 2
  local flags=() ; while [ "$1" != "--" ]; do flags+=("$1"); shift; done; shift
  irspec digitize convert "img/$img" --name "$name" "${flags[@]}" \
    --out "csv/$name.csv" --plain-out "plain/${name}_plain.csv" \
    --overlay "check/${name}_overlay.png" --check "$1" --peaklist | tee "check/$name.log"
}

# Printed-style IR, linear x axis, 6 ticks; the two ends of the y axis are printed
run ESTER synthetic_ir_ester.png \
  --palleros --x-ticks 3500,3000,2500,2000,1500,1000 --y-ends 72.70:24.50 -- \
  "3027,2949,1717,1636,1450,1314,1203,1170,979,863,767"

# Printed-style IR, 2:1 change of x scale at 2000 cm-1; the scan is 0.18 deg tilted
run KETONE synthetic_ir_ketone.png \
  --palleros --x-ticks 4000,3500,3000,2500,2000,1500,1000 --y-ends 54.57:-19.35 -- \
  "1648.4,1592.5,1447.6,1275.9,943.7,917.9,704.0"

# Spectrometer-window screenshots -- tick values read by tesseract; --check = the labels
# printed in the window
run AMIDE synthetic_omnic_amide.png --omnic -- \
  "3324.94,3161.15,1877.18,1654.05,1610.97,1563.68,1506.18,1440.31,1369.14,1326.61,1225.64,1171.46,1107.38,1014.66,968.00,837.16,808.30,796.17,713.90,684.05"
run ETHER synthetic_omnic_ether.png --omnic -- \
  "3284.98,3132.08,3072.10,2981.77,2927.71,2884.32,1659.31,1606.54,1555.10,1510.0,1447.66,1306.24,1245.33,1174.68,1116.25,1047.12,968.51,923.44,837.86,784.77,743.75"
