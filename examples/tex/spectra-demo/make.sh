#!/usr/bin/env bash
# Regenerates csv/ and check/ from img/ with tools/spectrum_digitize.py.
# Run from this folder:  bash make.sh      (then build spectra-demo.tex)
# Each NMR run writes its whole \labplot call to check/NAME.tex (--tex-out),
# which spectra-demo.tex \inputs: nothing is pasted by hand. The MS peak list
# (check/MS_*.list) is pasted, as `ms` has no --tex-out.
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
nmr() {  # NAME IMAGE CAPTION ARGS...
  local name=$1 img=$2 cap=$3; shift 3
  python3 $T/spectrum_digitize.py nmr "img/$img" "$@" \
    --out "csv/$name.csv" --peaks-out "csv/${name}_peaks.csv" --list-out "check/$name.list" \
    --overlay "check/${name}_overlay.png" --tex-out "check/$name.tex" --caption "$cap" > "check/$name.log"
  echo "$name: exit $?"
}

# Palleros Fig. 22.12a -- 121 equal ticks one m/z apart; the '50' mark is the y
# axis itself, so the first tick found is 51. --labels = the m/z printed on it.
ms MS_METHYL_CINNAMATE Palleros_Fig22-12a_MS_methyl-trans-cinnamate.png 51:1 0:20 51,63,77,91,103,131,162

# Palleros Fig. 22.5 -- --check = LR6's hand read-out
nmr C13_METHYL_CINNAMATE Palleros_Fig22-5_13C-NMR_methyl-trans-cinnamate.png \
  'The default labels (\texttt{--label-style follow}): each just above its own line; the crowded group fanned at its own height. The solvent is marked as the book marks it.' \
  --x-ticks 200:-20 --solvent 77.16 --check "167.5,145.0,134.6,130.6,129.1,128.3,117.9,51.9"
# the same figure, labels on one level (--label-style top)
nmr C13_METHYL_CINNAMATE_TOP Palleros_Fig22-5_13C-NMR_methyl-trans-cinnamate.png \
  'The same data with \texttt{--label-style top}: every label on one level, as a spectrometer prints them.' \
  --x-ticks 200:-20 --solvent 77.16 --label-style top

# Palleros Fig. 21.10 -- an expansion inset (138-126 ppm) on its own ruler. --check =
# LR4-5's hand read-out; --check-px 4 because its 127.83 reads 127.854, 3.1 px
# of the inset away (the inset is 0.0078 ppm/px). Default layout: the inset
# drawn inside the plot, where the book has it; then the same as two plots.
nmr C13_CINNAMYL_ALCOHOL Palleros_Fig21-10_13C-NMR_trans-cinnamyl-alcohol.png \
  '\textit{trans}-Cinnamyl alcohol, \textsuperscript{13}C; the expansion inside the plot, where the book has it (the default, \texttt{--inset-layout figure}).' \
  --x-ticks 200:-20 --inset 138:-2 --solvent 77.16 --decimals 1 --check-px 4 \
  --check "137.07,131.01,128.95,128.88,127.83,126.78,63.4"
nmr C13_CINNAMYL_ALCOHOL_SEP Palleros_Fig21-10_13C-NMR_trans-cinnamyl-alcohol.png \
  '\textit{trans}-Cinnamyl alcohol, \textsuperscript{13}C, with \texttt{--inset-layout separate}: the main plot \ldots' \
  --x-ticks 200:-20 --inset 138:-2 --solvent 77.16 --decimals 1 --inset-layout separate

# Palleros Fig. 21.7 -- the solvent stands 0.9 ppm from the CH-OH line; two
# lines run off the top of the figure (read just below the cut, flagged '*')
nmr C13_BENZHYDROL Palleros_Fig21-7_13C-NMR_benzhydrol.png \
  'Benzhydrol, \textsuperscript{13}C; the line at 0~ppm is TMS, left unlabelled.' \
  --x-ticks 200:-20 --solvent 77.16

# Palleros Fig. 22.4 -- 1H, 500 MHz: two insets (the second needs a shorter
# ruler than the default --ruler-frac; the tool looks again by itself), five
# integrals, J from the insets, integrals as H of C10H10O2. The book leaves
# its CHCl3 line (7.27) unmarked: --solvent-style none.
nmr H1_METHYL_CINNAMATE Palleros_Fig22-4_1H-NMR_methyl-trans-cinnamate.png \
  'Methyl \textit{trans}-cinnamate, \textsuperscript{1}H, 500~MHz, as the book lays it out; one label per multiplet, with its integral (\texttt{--label-integrals}).' \
  --x-ticks 10:-1 --inset 7.8:-0.1 --inset 6.5:-0.1 --solvent 7.26 --solvent-style none --decimals 2 \
  --mhz 500 --protons 10 --label-integrals --multiplets-out csv/H1_METHYL_CINNAMATE_mult.csv
