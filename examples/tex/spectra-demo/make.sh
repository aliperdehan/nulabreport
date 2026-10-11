#!/usr/bin/env bash
# Regenerates csv/ and check/ from img/ with tools/spectrum_digitize.py.
# Run from this folder:  bash make.sh      (then build spectra-demo.tex)
# The peak lists it prints (check/*.list, line 1 the \labplot options) are
# pasted into spectra-demo.tex by hand, as a report would.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
T=../../../tools
mkdir -p csv check

ms() {  # NAME IMAGE X-TICKS Y-TICKS PRINTED-LABELS
  python3 $T/spectrum_digitize.py ms "img/$2" --x-ticks "$3" --y-ticks "$4" --check "$5" --labels "$5" \
    --out "csv/$1.csv" --peaks-out "csv/$1_peaks.csv" --list-out "check/$1.list" \
    --overlay "check/$1_overlay.png" > "check/$1.log"
  echo "$1: exit $?"
}
nmr() {  # NAME IMAGE ARGS...
  local name=$1 img=$2; shift 2
  python3 $T/spectrum_digitize.py nmr "img/$img" "$@" \
    --out "csv/$name.csv" --peaks-out "csv/${name}_peaks.csv" --list-out "check/$name.list" \
    --overlay "check/${name}_overlay.png" > "check/$name.log"
  echo "$name: exit $?"
}

# Palleros Fig. 22.12a -- 121 equal ticks one m/z apart; the '50' mark is the y
# axis itself, so the first tick found is 51. --labels = the m/z printed on it.
ms MS_METHYL_CINNAMATE Palleros_Fig22-12a_MS_methyl-trans-cinnamate.png 51:1 0:20 51,63,77,91,103,131,162

# Palleros Fig. 22.5 -- --check = LR6's hand read-out
nmr C13_METHYL_CINNAMATE Palleros_Fig22-5_13C-NMR_methyl-trans-cinnamate.png --x-ticks 200:-20 \
  --solvent 77.16 --check "167.5,145.0,134.6,130.6,129.1,128.3,117.9,51.9"
# the same figure, labels on one level (--label-style top)
nmr C13_METHYL_CINNAMATE_TOP Palleros_Fig22-5_13C-NMR_methyl-trans-cinnamate.png --x-ticks 200:-20 \
  --solvent 77.16 --label-style top

# Palleros Fig. 21.10 -- an expansion inset (138-126 ppm) on its own ruler. --check =
# LR4-5's hand read-out; --check-px 4 because its 127.83 reads 127.854, 3.1 px
# of the inset away (the inset is 0.0078 ppm/px)
nmr C13_CINNAMYL_ALCOHOL Palleros_Fig21-10_13C-NMR_trans-cinnamyl-alcohol.png --x-ticks 200:-20 \
  --inset 138:-2 --solvent 77.16 --decimals 2 --check-px 4 \
  --check "137.07,131.01,128.95,128.88,127.83,126.78,63.4"

# Palleros Fig. 21.7 -- the solvent stands 0.9 ppm from the CH-OH line; two
# lines run off the top of the figure (read just below the cut, flagged '*')
nmr C13_BENZHYDROL Palleros_Fig21-7_13C-NMR_benzhydrol.png --x-ticks 200:-20 --solvent 77.16
