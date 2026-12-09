#!/usr/bin/env bash
# =============================================================================
#  nulabreport — installer
#
#  Makes this folder visible to LaTeX and to pandoc, without copying anything
#  into your TeX Live installation. The links it makes:
#
#     $TEXMFHOME/tex/latex/nulabreport   ->  this folder's package/ (only the package is on TeX's search path)
#     <pandoc data dir>/csl/{nu-labreport,ieee}.csl  ->  the CSLs in package/metadata/
#
#  Everything stays here, so this folder remains the single source of truth:
#  put it under git, edit it, hand it to a classmate.
#
#  Run it again any time — it is safe to repeat.
#
#  Usage:   bash scripts/install.sh            install / repair
#           bash scripts/install.sh --uninstall  remove the links only
# =============================================================================
set -uo pipefail

# Git Bash and Cygwin: `ln -s` would quietly make a COPY there (no symlink privilege), and this script would say "linked".
case "$(uname -s)" in
  MSYS*|MINGW*|CYGWIN*)
    echo "This is Windows: run scripts\\install.cmd (in Command Prompt or PowerShell) instead. It makes a junction, or a copy it tells you about." >&2
    exit 1 ;;
esac

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # the package folder, one above scripts/
GREEN=$'\033[32m'; RED=$'\033[31m'; DIM=$'\033[2m'; OFF=$'\033[0m'
ok()   { printf '  %sok%s   %s\n'   "$GREEN" "$OFF" "$1"; }
bad()  { printf '  %sfail%s %s\n'   "$RED"   "$OFF" "$1"; }
note() { printf '  %s%s%s\n'        "$DIM"   "$1"   "$OFF"; }

# --- where LaTeX looks for personal packages ---------------------------------
TEXMFHOME="$(kpsewhich -var-value=TEXMFHOME 2>/dev/null || true)"
if [ -z "$TEXMFHOME" ]; then
  # sensible fallbacks if kpsewhich is not on PATH
  case "$(uname -s)" in
    Darwin) TEXMFHOME="$HOME/Library/texmf" ;;
    *)      TEXMFHOME="$HOME/texmf" ;;
  esac
fi
TEXDIR="$TEXMFHOME/tex/latex"
TEXLINK="$TEXDIR/nulabreport"

# --- where pandoc looks for citation styles ----------------------------------
PANDOC_DATA="$(pandoc --version 2>/dev/null | sed -n 's/^User data directory: //p' | head -1)"
if [ -z "$PANDOC_DATA" ]; then
  case "$(uname -s)" in
    Darwin) PANDOC_DATA="$HOME/.local/share/pandoc" ;;
    *)      PANDOC_DATA="$HOME/.local/share/pandoc" ;;
  esac
fi
CSLDIR="$PANDOC_DATA/csl"
CSL_FILES=(nu-labreport.csl ieee.csl)

if [ "${1:-}" = "--uninstall" ]; then
  echo "Removing links (the files in $HERE are left alone)"
  [ -L "$TEXLINK" ] && rm "$TEXLINK" && ok "removed $TEXLINK"
  for csl in "${CSL_FILES[@]}"; do
    link="$CSLDIR/$csl"
    if [ -L "$link" ] && [ "$(readlink "$link")" = "$HERE/package/metadata/$csl" ]; then
      rm "$link" && ok "removed $link"
    fi
  done
  exit 0
fi

echo
echo "Installing nulabreport from:"
echo "  $HERE"
echo

# --- 1. LaTeX ----------------------------------------------------------------
echo "LaTeX package"
mkdir -p "$TEXDIR"
if [ -e "$TEXLINK" ] && [ ! -L "$TEXLINK" ]; then
  bad "$TEXLINK exists and is not a symlink — move it aside first"
else
  ln -sfn "$HERE/package" "$TEXLINK"
  ok "linked $TEXLINK"
fi

# --- 2. pandoc citation style ------------------------------------------------
echo "Citation styles"
mkdir -p "$CSLDIR"
for csl in "${CSL_FILES[@]}"; do
  link="$CSLDIR/$csl"
  if [ -L "$link" ] && [ "$(readlink "$link")" = "$HERE/package/metadata/$csl" ]; then
    ok "linked $link"
  elif [ -e "$link" ] || [ -L "$link" ]; then
    if cmp -s "$HERE/package/metadata/$csl" "$link"; then ok "$link already has the bundled style"
    else bad "$link exists and differs from the bundled style — move it aside first"; fi
  elif ln -s "$HERE/package/metadata/$csl" "$link"; then
    ok "linked $link"
  fi
done

# --- 3. verify ---------------------------------------------------------------
echo
echo "Checking"
FOUND="$(kpsewhich nulabreport.sty 2>/dev/null || true)"
if [ -n "$FOUND" ]; then ok "LaTeX finds nulabreport.sty  ($FOUND)"
else
  bad "LaTeX cannot find nulabreport.sty"
  note "TEXMFHOME is reported as: $TEXMFHOME"
  note "Check it with:  kpsewhich -var-value=TEXMFHOME"
fi

IRSPEC="$(kpsewhich irspec.sty 2>/dev/null || true)"
if [ -n "$IRSPEC" ]; then ok "LaTeX finds irspec.sty  ($IRSPEC)"
else
  bad "LaTeX cannot find irspec.sty, which nulabreport 2 loads for plots"
  note "Install it with:  pip install irspec  then  irspec tex link   (or copy irspec.sty into TEXMFHOME)"
fi

LOGO="$(kpsewhich nu-logo.png 2>/dev/null || true)"
if [ -n "$LOGO" ]; then ok "LaTeX finds nu-logo.png"
else note "nu-logo.png not found by kpsewhich; a course folder's assets/ copy will still work"; fi

CHEM="$(kpsewhich chemicals.tex 2>/dev/null || true)"
if [ -n "$CHEM" ]; then ok "LaTeX finds chemicals.tex (the compound library)"
else note "chemicals.tex not found by kpsewhich"; fi

for csl in "${CSL_FILES[@]}"; do
  if [ -e "$CSLDIR/$csl" ]; then ok "pandoc finds $csl"
  else bad "pandoc will not find $csl"; fi
done

for tool in pandoc lualatex; do
  if command -v "$tool" >/dev/null 2>&1; then ok "$tool is installed"
  else bad "$tool is NOT installed"; fi
done

echo
echo "To start a new report folder (see the manual, 'A new report folder'):"
echo "  From the nulabreport folder:"
echo '    bash templates/new-report.sh CHEM212L dummy "<new folder>"'
echo '    cd "<new folder>" && pdfmd report.md'
echo "  CHEM220L and PHYS161 are also supported. Use empty for headings only."
echo "  The course folder's .pdfmd/config.yaml names the kit (options: kit: nulabreport:orgchem)."
echo
echo "Or start from a template:  $HERE/templates/"
echo "Later, to update without disturbing your own chemicals.tex / nulab.bib:"
echo "  python3 $HERE/scripts/update.py status"
echo
echo "The manual is docs/nulabreport-manual.tex in this folder; build the PDF with docs/build-manual.sh."
echo
