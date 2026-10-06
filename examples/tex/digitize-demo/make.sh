#!/usr/bin/env bash
# Regenerates csv/, plain/ and check/ from img/ with tools/ir_digitize.py.
# Run from this folder:  bash make.sh      (then build digitize-demo.tex)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
T=../../../tools
mkdir -p csv plain check

run() {  # NAME IMAGE LAYOUT-FLAGS... -- CHECK-PEAKS
  local name=$1 img=$2; shift 2
  local flags=() ; while [ "$1" != "--" ]; do flags+=("$1"); shift; done; shift
  python3 $T/ir_digitize.py convert "img/$img" --name "$name" "${flags[@]}" \
    --out "csv/$name.csv" --plain-out "plain/${name}_plain.csv" \
    --overlay "check/${name}_overlay.png" --check "$1" --peaklist | tee "check/$name.log"
}

# Palleros Fig. 22.3 -- linear x axis, 6 ticks; ends of the y axis read off the figure
run METHYL_TRANS_CINNAMATE Palleros_Fig22-3_IR_methyl-trans-cinnamate.png \
  --palleros --x-ticks 3500,3000,2500,2000,1500,1000 --y-ends 72.70:24.50 -- \
  "3027.1,2948.8,1717.2,1636.4,1449.7,1314.5,1202.6,1170.1,979.4,863.2,767.6"

# Palleros Fig. 21.2 -- 2:1 change of x scale at 2000 cm-1; the scan is 0.18 deg tilted
run BENZOPHENONE Palleros_Fig21-2_IR_benzophenone.png \
  --palleros --x-ticks 4000,3500,3000,2500,2000,1500,1000 --y-ends 54.57:-19.35 -- \
  "1648.4,1592.5,1447.6,1275.9,943.7,917.9,704.0"

# OMNIC screenshots -- tick values read by tesseract; --check = OMNIC's own peak labels
run ACETAMINOPHEN omnic_acetaminophen.png --omnic -- \
  "3324.94,3161.15,1877.18,1654.05,1610.97,1563.68,1506.18,1440.31,1369.14,1326.61,1225.64,1171.46,1107.38,1014.66,968.00,837.16,808.30,796.17,713.90,684.05,624.97,603.74"
# (a subset of OMNIC's labels: the --peaklist stagger is cumulative, so 29 labels in the
#  fingerprint would walk 60 %T down the plot -- pick the bands the report discusses)
run PHENACETIN omnic_phenacetin.png --omnic -- \
  "3284.98,3132.08,3072.10,2981.77,2927.71,2884.32,1659.31,1606.54,1555.10,1510.0,1447.66,1306.24,1245.33,1174.68,1116.25,1047.12,968.51,923.44,837.86,784.77,743.75"
