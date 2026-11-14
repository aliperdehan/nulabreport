#!/usr/bin/env bash
# =============================================================================
#  nulabreport — set up a fresh Linux sandbox to build and verify reports
#
#  Run this once in a new Claude session's container (NOT on the author's Mac — their
#  machine already has everything; see ../nulabreport-manual.pdf §2 instead).
#
#      bash dependencies/setup-sandbox.sh
#
#  Package names below are verified against a Debian/Ubuntu TeX Live 2023 by
#  asking dpkg which package owns each .sty the style actually loads. On a real
#  TeX Live installation use tlmgr and the CTAN names listed in README.md.
# =============================================================================
set -euo pipefail

APT_PACKAGES=(
  # --- LaTeX: which package owns which style file was checked with dpkg -S ---
  texlive-latex-base          # geometry, tabularx
  texlive-latex-recommended   # caption, eso-pic, etoolbox, float, fontspec, unicode-math
  texlive-latex-extra         # titlesec, cleveref, csquotes, enumitem, multirow, wrapfig, booktabs
  texlive-science             # siunitx, mhchem, chemmacros
  texlive-pictures            # chemfig (fallback only — see "fonts and chemfig" below)
  texlive-luatex              # lualatex (first-choice engine)
  texlive-xetex               # xelatex (fallback)
  texlive-fonts-recommended   # TeX Gyre Termes + Termes Math, the sandbox stand-in
  lmodern                     # lmodern.sty -- pulled in by pandoc's own default LaTeX
                               # template (\usepackage{lmodern}) but NOT actually provided
                               # by texlive-fonts-recommended on Ubuntu noble, despite dpkg
                               # listing that package as installed -- confirmed by kpsewhich
                               # failing and a fresh `apt-get install lmodern` pulling in a
                               # real, separate 9.5MB package. Verified 2026-09-16 building
                               # the IR peer-share PDF: every engine failed until this was
                               # added, with pdfmd.py's own truncated error output pointing
                               # nowhere near the real cause (see CLAUDE.md secs. 2 and 4).
  pandoc                      # 3.x; the Lua filter uses the pandoc 3 Table AST
  poppler-utils               # pdftoppm / pdftotext, used to verify output
)

PIP_PACKAGES=(
  pypdf                 # page sizes and /Rotate — how landscape pages are checked
  pillow                # pixel measurement of rendered pages
  numpy                 # scan, spectrum and geometry checks
  scipy                 # tools/gel_tool.py (peak finding), its smoke-test section
  pdfplumber            # rules and word boxes of a built PDF (the split grid table check)
  citeproc-py-styles    # ~2500 CSL styles offline, if another one is ever needed
)

echo "== apt =="
apt-get update -qq
apt-get install -y --no-install-recommends "${APT_PACKAGES[@]}"

echo "== pip =="
pip install --quiet --break-system-packages "${PIP_PACKAGES[@]}"

echo "== fonts =="
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEXMFHOME="$(kpsewhich -var-value=TEXMFHOME 2>/dev/null || echo "$HOME/texmf")"
shopt -s nullglob
FONT_FILES=("$HERE"/vendor/fonts/*.otf "$HERE"/vendor/fonts/*.ttf)
shopt -u nullglob
if [ "${#FONT_FILES[@]}" -gt 0 ]; then
  mkdir -p /usr/local/share/fonts/nulabreport
  cp "${FONT_FILES[@]}" /usr/local/share/fonts/nulabreport/
  fc-cache -f > /dev/null
  echo "   installed bundled fonts: ${#FONT_FILES[@]} file(s)"
else
  echo "   no bundled fonts (dependencies/vendor/fonts/ is empty)."
  echo "   Builds will fall back to TeX Gyre Termes — fine for development,"
  echo "   but not pixel-identical to the author's machine. See README.md."
fi

echo "== chemfig (bundled, pinned to the author's installed version) =="
if [ -f "$HERE/vendor/chemfig/chemfig.sty" ]; then
  mkdir -p "$TEXMFHOME/tex/generic"
  ln -sfn "$HERE/vendor/chemfig" "$TEXMFHOME/tex/generic/chemfig-bundled"
  (mktexlsr "$TEXMFHOME" > /dev/null 2>&1) || (texhash "$TEXMFHOME" > /dev/null 2>&1) || true
  BUNDLED_V="$(sed -n 's/.*\\CFver *{\([0-9.]*\)}.*/\1/p' "$HERE/vendor/chemfig/chemfig.tex" | head -1)"
  APT_V="$(dpkg -s texlive-pictures 2>/dev/null | sed -n 's/^Version: //p')"
  echo "   linked bundled chemfig v${BUNDLED_V:-?} into TEXMFHOME (takes priority over"
  echo "   apt's texlive-pictures${APT_V:+ ($APT_V)} via kpsewhich's search order)"
else
  echo "   no bundled chemfig (dependencies/vendor/chemfig/ is empty) — using apt's texlive-pictures."
fi

echo
echo "== check =="
for tool in pandoc lualatex xelatex pdflatex pdftoppm; do
  command -v "$tool" >/dev/null && echo "  ok   $tool" || echo "  MISS $tool"
done
python3 - <<'PY'
for m in ("pypdf", "PIL", "numpy", "scipy", "pdfplumber"):
    try:
        __import__(m); print(f"  ok   python {m}")
    except ImportError:
        print(f"  MISS python {m}")
PY
echo
echo "Now run:  bash dependencies/smoke-test.sh"
