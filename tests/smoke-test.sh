#!/usr/bin/env bash
# =============================================================================
#  nulabreport — smoke test
#
#  Builds LR_sample.md with all three engines and checks the things that have
#  actually broken before. Run it after setup-sandbox.sh, and again after ANY
#  change to nulabreport.sty or nulabreport.lua.
#
#      bash tests/smoke-test.sh            everything; the slow sections run side by side
#      bash tests/smoke-test.sh --quick    skip the slow ones (parts mode, templates and
#                                                 snippets, plot cache, biochemistry reports and the two
#                                                 focused multicolumn, wide-table and caption checks): about 8 minutes
#      bash tests/smoke-test.sh --serial   everything, one section after another
#      bash tests/smoke-test.sh --force    run even if nothing changed (see below)
#      bash tests/smoke-test.sh --table-spans  run only the merged-cell PDF and DOCX checks
#      bash tests/smoke-test.sh --biochem-parity  run only the biochemistry PDF and DOCX check
#      bash tests/smoke-test.sh --chem341l-starter  build and check the CHEM341L starter in both formats
#      bash tests/smoke-test.sh --chemical-options  run only the compound-table options check
#      bash tests/smoke-test.sh --multicols-tables  run only the oversized multicolumn table check
#      bash tests/smoke-test.sh --caption-citations  run only the compound caption citation check
#      bash tests/smoke-test.sh --wide-tables  run only the wide table in multicolumn text check
#
#  Exit status is 0 only if every check passes. --quick is for the edit loop; the full run is the
#  one that must pass before anything is shown or pushed.
#
#  Skipping (v1.28.10): when a run passes, tests/smoke-hash.py remembers a hash of everything
#  the test reads (in the temporary directory). A later run whose hash is the same -- a
#  `%` comment line in a .sty/.tex file does not count -- prints so and exits 0 without running: a full
#  pass covers a quick run, not the other way round. The hash is taken when the run starts. It cannot see
#  an installed font or a TeX Live update: use --force then. `python3 tests/smoke-hash.py explain`
#  lists what changed since the last pass.
# =============================================================================
set -uo pipefail

MODE=parallel
FORCE=""
for arg in "$@"; do
  case "$arg" in
    --quick)  MODE=quick ;;
    --serial) MODE=serial ;;
    --force)  FORCE=1 ;;
    --table-spans) MODE=table-spans ;;
    --biochem-parity) MODE=biochem-parity ;;
    --chem341l-starter) MODE=chem341l-starter ;;
    --chemical-options) MODE=chemical-options ;;
    --multicols-tables) MODE=multicols-tables ;;
    --caption-citations) MODE=caption-citations ;;
    --wide-tables) MODE=wide-tables ;;
    -h|--help) sed -n '2,25p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg (try --help)" >&2; exit 2 ;;
  esac
done

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)" || exit 2
PACKAGE="$HERE/package"
META="$PACKAGE/metadata"
LIBRARY="$PACKAGE/library"
TEMP_ROOT="$(cd "${TMPDIR:-/tmp}" && pwd -P)" || exit 2
case "$TEMP_ROOT/" in
  "$HERE/"*) echo "TMPDIR must be outside the checkout" >&2; exit 2 ;;
esac
# A tracked symlink that is a plain text file (a checkout made without symlinks, as on Windows by default) cannot
# work: the legacy CHEM101L template and examples still need their real link targets.
if git -C "$HERE" rev-parse --git-dir >/dev/null 2>&1; then
  TRACKED_LINKS="$(git -C "$HERE" ls-files -s | awk -F'\t' '$1 ~ /^120000 / {print $2}')"
  NOT_LINKS="$(while IFS= read -r p; do
    [ -z "$p" ] || [ -L "$HERE/$p" ] || printf '%s\n' "$p"
  done <<< "$TRACKED_LINKS")"
  if [ -n "$NOT_LINKS" ]; then
    echo "$(printf '%s\n' "$NOT_LINKS" | wc -l | tr -d ' ') tracked symlinks in $HERE are plain files (e.g. $(printf '%s\n' "$NOT_LINKS" | head -1)): this checkout was made without symlinks." >&2
    echo "On Windows: turn on Developer Mode, then clone again with  git clone -c core.symlinks=true <url>  (see README, Install). Nothing was run." >&2
    exit 2
  fi
  DANGLING_LINKS="$(while IFS= read -r p; do
    if [ -L "$HERE/$p" ] && [ ! -e "$HERE/$p" ]; then printf '%s\n' "$p"; fi
  done <<< "$TRACKED_LINKS")"
  if [ -n "$DANGLING_LINKS" ]; then
    printf 'Tracked symlinks with missing targets:\n%s\n' "$DANGLING_LINKS" >&2
    exit 2
  fi
fi
WORK="$(mktemp -d "$TEMP_ROOT/nulabreport-smoke.XXXXXXXX")" || exit 2
trap 'rm -rf "$WORK"' EXIT
export TMPDIR="$TEMP_ROOT" PYTHONDONTWRITEBYTECODE=1
export XDG_CONFIG_HOME="$WORK/xdg-config" XDG_DATA_HOME="$WORK/xdg-data"
export PDFMD_CONFIG=off PDFMD_NO_PROMPT=1
export TEXMFVAR="$WORK/texmf-var" TEXMFCONFIG="$WORK/texmf-config" TEXMFCACHE="$WORK/texmf-cache"
# LuaTeX needs absolute writes for its isolated font cache.
export openout_any=a
mkdir -p "$TEXMFVAR" "$TEXMFCONFIG" "$TEXMFCACHE" || exit 2
# v1.27.10: metadata.yaml turns pdfmd's rebuild cache on, so every build here would use it: keep it in $WORK,
# never the user's ~/.cache/pdfmd
# (pdfmd on Windows keeps its cache in %LOCALAPPDATA%\pdfmd and does not read XDG_CACHE_HOME there, so both are set; elsewhere
# the second does nothing)
use_cache_home() {
  export XDG_CACHE_HOME="$1"
  case "$(uname -s)" in
    MSYS*|MINGW*|CYGWIN*)
      LOCALAPPDATA="$(cygpath -w "$1")" || return 1
      export LOCALAPPDATA ;;
  esac
}
use_cache_home "$WORK/xdg-cache"
# TEXINPUTS for a native TeX: on Windows (Git Bash) it needs a drive path and ';'; the MSYS /d/... form is not converted
texinputs_for() {
  case "$(uname -s)" in
    MSYS*|MINGW*|CYGWIN*) printf '%s;' "$(cygpath -m "$1")" ;;
    *) printf '%s:' "$1" ;;
  esac
}
# One date for the whole run (v1.27.10): reports print \today, and a run that crossed midnight compared a build
# dated the 10th with one dated the 11th. TeX reads SOURCE_DATE_EPOCH for \today only with FORCE_SOURCE_DATE=1.
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(date +%s)}" FORCE_SOURCE_DATE=1
# Resolve once so the fingerprint and the test use the same executable.
SMOKE_PDFMD="$(command -v pdfmd || true)"
export SMOKE_PDFMD
SPDFMD=()
if [ -n "$SMOKE_PDFMD" ]; then SPDFMD=("$SMOKE_PDFMD"); fi
# Use the same irspec installation for its CLI, Python imports and input fingerprint.
IRSPEC_SRC="${IRSPEC_SRC:-$HOME/dev/py/irspec/src}"
if ! python3 -c 'import irspec' 2>/dev/null && [ -d "$IRSPEC_SRC/irspec" ]; then
  export PYTHONPATH="$IRSPEC_SRC${PYTHONPATH:+:$PYTHONPATH}"
fi
IRSPEC=()
if python3 -c 'import irspec' 2>/dev/null; then IRSPEC=(python3 -m irspec.cli); fi
FAILED=0
pass() { printf '  ok   %s\n' "$1"; }
# (a failure in a background section cannot set FAILED here, so it is written to a file as well)
fail() { printf '  FAIL %s\n' "$1"; FAILED=1; echo "$1" >> "$WORK/failures"; }
# Check the live search path before consulting stamps: ignored build files
# would otherwise be able to escape the input fingerprint.
if command -v kpsewhich >/dev/null &&
   git -C "$HERE" ls-files --error-unmatch package/nulabreport.sty >/dev/null 2>&1; then
  if python3 "$HERE/tests/test_tex_search_path.py" > "$WORK/tex-search-path.txt" 2>&1; then
    pass "the package-only TeX tree exposes only package files"
  else
    fail "unexpected TeX inputs in the package tree"
    cat "$WORK/tex-search-path.txt" >&2
    exit "$FAILED"
  fi
fi
if ! kpsewhich irspec.sty >/dev/null; then
  fail "TeX cannot find irspec.sty (see README, Install)"
  exit "$FAILED"
fi
# Nothing changed since the last pass? Then there is nothing to run (see the header).
SMOKE_HASH="$HERE/tests/smoke-hash.py"
LEVEL=full; [ "$MODE" = quick ] && LEVEL=quick
HAVE_SNAP=""
if [[ "$MODE" == parallel || "$MODE" == quick || "$MODE" == serial ]] && [ -f "$SMOKE_HASH" ] &&
   python3 "$SMOKE_HASH" snapshot "$WORK/inputs.json" 2>/dev/null; then
  HAVE_SNAP=1
  if [ -z "$FORCE" ] && python3 "$SMOKE_HASH" check "$WORK/inputs.json" "$LEVEL"; then exit 0; fi
fi
# need_py SECTION MODULE...: a FAIL line that names what python3 lacks, rather than a traceback that drops the
# section's checks without one (v1.27.10: a Homebrew upgrade took numpy away from `python3`)
need_py() {
  local missing
  missing="$(python3 -c 'import importlib.util, sys; print(" ".join(m for m in sys.argv[1:] if importlib.util.find_spec(m) is None))' "${@:2}" 2>/dev/null)" \
    || missing="(python3 did not run)"
  [ -z "$missing" ] || fail "$1: $(command -v python3) has no $missing, so its checks did not run"
}
# have_font FAMILY: is it installed? fc-list where there is one (macOS, Linux); only without it (Windows has none)
# LuaTeX's own font database, which is what the builds use. The list is captured first: under `pipefail`,
# `fc-list | grep -q` reports failure when grep exits early and fc-list dies of SIGPIPE.
have_font() {
  local list
  if command -v fc-list >/dev/null 2>&1; then
    list="$(fc-list : family 2>/dev/null)"
    grep -qi -- "$1" <<< "$list"
  else
    list="$(luaotfload-tool --find="$1" 2>&1)"
    grep -qF -- "Font \"$1\" found!" <<< "$list"
  fi
}

# pdftotext: Poppler's, asked for UTF-8 text and LF line ends. Its defaults follow the platform (on Windows the code page
# and CRLF: a wrapped line left a \r in the text and an en dash came out as a hyphen), and Git for Windows ships Xpdf's
# pdftotext, which has no -bbox and sits before Poppler on PATH. On macOS and Linux both options are Poppler's defaults.
if command -v pdftotext >/dev/null 2>&1; then
  if pdftotext -v 2>&1 | grep -qi poppler; then
    pdftotext() { command pdftotext -enc UTF-8 -eol unix "$@"; }
  else
    echo "pdftotext on PATH ($(command -v pdftotext)) is not Poppler's. Put Poppler's bin folder first on PATH and run again." >&2
    exit 2
  fi
fi

section_table_spans() {
  echo "== merged table cells =="
  if [ "${#SPDFMD[@]}" -eq 0 ] || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs pdfmd and Poppler)"
    return
  fi
  local dir="$WORK/table-spans"
  if ! mkdir "$dir" ||
     ! cp "$META/nulabreport.lua" "$HERE/tests"/table-spans{,-grid}.md "$dir/" ||
     ! printf '\\usepackage{nulabreport}\n\\labsetup{furniture=false}\n' > "$dir/preamble.tex"; then
    fail "could not stage the merged-cell fixture"
    return
  fi
  local fixture
  for fixture in table-spans table-spans-grid; do
    if (
      cd "$dir" || exit 1
      "${SPDFMD[@]}" "$fixture.md" --no-cache --no-stamp --no-backup -o "$fixture.pdf" &&
      "${SPDFMD[@]}" "$fixture.md" --no-cache --no-stamp --no-backup --to docx -o "$fixture.docx" &&
      pdftotext -bbox "$fixture.pdf" "$fixture.html" &&
      python3 - "$fixture" <<'PYEOF'
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

fixture = sys.argv[1]
words = {}
for word in ET.parse(f"{fixture}.html").iterfind(".//{*}word"):
    if word.text in {"Vertical", "Block", "Aone", "Atwo", "Cfour", "Cfive",
                     "Third", "Horizontal", "Cthree"}:
        assert word.text not in words, word.text
        words[word.text] = (float(word.get("yMin")), float(word.get("xMax")))
for label, upper, lower in (("Vertical", "Aone", "Atwo"), ("Block", "Cfour", "Cfive")):
    assert words[upper][0] < words[label][0] < words[lower][0], (label, words)
assert words["Horizontal"][0] == words["Cthree"][0], words
assert abs(words["Vertical"][1] - words["Third"][1]) < 1, words

w = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
def value(node, path, default=None):
    match = node.find(path, w)
    return match.get(f"{{{w['w']}}}val", default) if match is not None else default

with ZipFile(f"{fixture}.docx") as archive:
    doc = ET.fromstring(archive.read("word/document.xml"))
table, = (t for t in doc.findall(".//w:tbl", w)
          if value(t, "w:tblPr/w:tblStyle") == "PdfmdGrid")
rows = [row.findall("w:tc", w) for row in table.findall("w:tr", w)]
combined_col = 1 if fixture == "table-spans" else 0
for cell, merge, width in ((rows[1][0], "restart", "1"), (rows[2][0], "continue", "1"),
                           (rows[4][combined_col], "restart", "2"),
                           (rows[5][combined_col], "continue", "2")):
    assert value(cell, "w:tcPr/w:vMerge") == merge, ET.tostring(cell)
    assert value(cell, "w:tcPr/w:gridSpan", "1") == width, ET.tostring(cell)
assert value(rows[1][0], "w:p/w:pPr/w:jc") == "right", ET.tostring(rows[1][0])
if fixture == "table-spans":
    assert value(rows[4][1], "w:p/w:pPr/w:jc") == "left", ET.tostring(rows[4][1])
PYEOF
    ) > "$dir/$fixture.build.log" 2>&1; then
      pass "$fixture: merged cell positions in PDF and native merges in DOCX"
    else
      fail "$fixture: merged table cells in the pdfmd build"
      tail -40 "$dir/$fixture.build.log"
    fi
  done
}
section_multicols_tables() {
  echo "== oversized multicolumn tables =="
  if [ "${#SPDFMD[@]}" -eq 0 ] || ! command -v lualatex >/dev/null || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs pdfmd, LuaLaTeX and Poppler)"
    return
  fi
  local dir="$WORK/multicols"
  mkdir "$dir" || { fail "could not stage the multicolumn fixtures"; return; }
  local style i
  for style in booktabs grid; do
    if (
      cd "$dir" || exit 1
      {
        printf '%s\n' '---' 'title: Multicolumn tables' "tablestyle: $style" \
          "pdfmd-options: {kit: 'nulabreport:genchem'}" '---' ''
        cat <<'MDEOF'
```{=latex}
\begin{multicols}{2}
\vspace*{.30\textheight}
\noindent\makebox[\linewidth][s]{Leftedge\hfill Rightedge}\par
```

| Wide A | Wide B |
|--------|--------|
| `mediumwidth123456789012` | `mediumwidth123456789012` |

Table: Wide table

| Headerrepeat | Value |
|--------------|-------|
MDEOF
        for ((i=1; i<=140; i++)); do printf '| Row%03d | %d |\n' "$i" "$i"; done
        cat <<'MDEOF'

Table: Tall table

```{=latex}
\end{multicols}
```
MDEOF
      } > "$style.md" &&
      "${SPDFMD[@]}" --no-cache --no-stamp --no-backup --no-attach-source -e lualatex "$style.md" &&
      pdftotext -bbox "$style.pdf" "$style.html" &&
      python3 - "$style.html" <<'PYEOF'
from collections import Counter
import re
import sys
from xml.etree import ElementTree as ET

pages = list(ET.parse(sys.argv[1]).iterfind(".//{*}page"))
words = [list(page.iterfind(".//{*}word")) for page in pages]
first = {word.text: word for word in words[0]}
right = float(first["Rightedge"].get("xMax"))
left = float(first["Leftedge"].get("xMin"))
wide = [word for page in words for word in page if word.text == "mediumwidth123456789012"]
assert len(wide) == 2, len(wide)
assert min(float(word.get("xMin")) for word in wide) >= left - 1
assert max(float(word.get("xMax")) for word in wide) <= right + 1, right
rows = Counter()
columns = set()
for index, page in enumerate(words):
    middle = float(pages[index].get("width")) / 2
    headers = {float(word.get("xMin")) >= middle: float(word.get("yMin"))
               for word in page if word.text == "Headerrepeat"}
    for word in page:
        if word.text and re.fullmatch(r"Row\d{3}", word.text):
            rows[word.text] += 1
            column = float(word.get("xMin")) >= middle
            columns.add((index, column))
            assert headers[column] < float(word.get("yMin")), (index, word.text, headers)
assert len({index for index, _ in columns}) >= 2 and len(columns) >= 3, columns
assert rows == Counter(f"Row{i:03d}" for i in range(1, 141)), rows
PYEOF
    ) > "$dir/$style.build.log" 2>&1; then
      pass "$style: wide table fits and 140 rows flow with repeated headers"
    else
      fail "$style: oversized multicolumn tables"
      tail -30 "$dir/$style.build.log"
    fi
  done
}

section_wide_tables() {
  echo "== wide tables in multicolumn text =="
  if [ "${#SPDFMD[@]}" -eq 0 ] || ! command -v lualatex >/dev/null || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs pdfmd, LuaLaTeX and Poppler)"
    return
  fi
  local dir="$WORK/wide-tables"
  mkdir "$dir" || { fail "could not stage the wide table fixtures"; return; }
  local style
  for style in booktabs grid; do
    if (
      cd "$dir" || exit 1
      {
        printf '%s\n' '---' 'title: Wide tables' "tablestyle: $style" \
          "pdfmd-options: {kit: 'nulabreport:genchem'}" '---' ''
        cat <<'MDEOF'
```{=latex}
\begin{multicols}{2}
\noindent\makebox[\linewidth][s]{Leftedge\hfill Rightedge}\par
```

BeforeWide text in the first column, which the table below must not shrink to.

| Colone | Coltwo | Colthree | Colfour | Colfive | Colsix | Colseven | Coleight |
|--------|--------|----------|---------|---------|--------|----------|----------|
| wcellA1 | wcellA2 | wcellA3 | wcellA4 | wcellA5 | wcellA6 | wcellA7 | wcellA8 |

Table: First wide table, with a caption long enough to run on across the whole text width and wrap. {.wide}

| Coleone | Coletwo | Colethree | Colefour | Colefive | Colesix | Coleseven | Coleeight |
|---------|---------|-----------|----------|----------|---------|-----------|-----------|
| wcellB1 | wcellB2 | wcellB3 | wcellB4 | wcellB5 | wcellB6 | wcellB7 | wcellB8 |

Table: Second wide table, directly after the first. {.wide}

AfterWide text goes back into the columns.

| Narrow | Value |
|--------|-------|
| narrowcell | 1 |

Table: Narrow table in its column

```{=latex}
\end{multicols}
```

| Colone | Coltwo | Colthree | Colfour | Colfive | Colsix | Colseven | Coleight |
|--------|--------|----------|---------|---------|--------|----------|----------|
| wcellC1 | wcellC2 | wcellC3 | wcellC4 | wcellC5 | wcellC6 | wcellC7 | wcellC8 |

Table: A wide table with no multicolumn block around it. {.wide}
MDEOF
      } > "wide-$style.md" &&
      "${SPDFMD[@]}" --no-cache --no-stamp --no-backup --no-attach-source -e lualatex "wide-$style.md" &&
      pdftotext -bbox "wide-$style.pdf" "wide-$style.html" &&
      python3 - "wide-$style.html" <<'PYEOF'
import re
import sys
from xml.etree import ElementTree as ET

words = {}
for page in ET.parse(sys.argv[1]).iterfind(".//{*}page"):
    for word in page.iterfind(".//{*}word"):
        words.setdefault(word.text, []).append(
            tuple(float(word.get(key)) for key in ("xMin", "yMin", "xMax", "yMax")))
left, right = words["Leftedge"][0][0], words["Rightedge"][0][2]
column = right - left
for tag in "ABC":
    cells = [words[f"wcell{tag}{i}"][0] for i in range(1, 9)]
    span = max(c[2] for c in cells) - min(c[0] for c in cells)
    assert span > 1.5 * column, (tag, span, column)
    if tag != "C":
        assert max(c[2] for c in cells) > right + column / 2, (tag, right)
before, after = words["BeforeWide"][0], words["AfterWide"][0]
first, second = words["wcellA1"][0], words["wcellB1"][0]
assert before[1] < first[1] < second[1] < after[1], (before, first, second, after)
assert left <= after[0] < left + 40, (after, left, right)   # the first column again, past its indent
narrow = words["narrowcell"][0]
assert narrow[0] >= left - 1 and narrow[2] - narrow[0] < column, (narrow, left, right)   # a column of its own
assert words["wcellC1"][0][1] > narrow[1]
text = open(sys.argv[1], encoding="utf-8").read()
assert len(re.findall(r">Table<", text)) == 4, "four tables should be numbered"
PYEOF
    ) > "$dir/$style.build.log" 2>&1; then
      pass "$style: wide tables close the columns, take the full width and the columns reopen"
    else
      fail "$style: wide tables in multicolumn text"
      tail -30 "$dir/$style.build.log"
    fi
  done
}

section_caption_citations() {
  echo "== compound caption citations =="
  if [ "${#SPDFMD[@]}" -eq 0 ] || ! command -v lualatex >/dev/null || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs pdfmd, LuaLaTeX and Poppler)"
    return
  fi
  local dir="$WORK/caption-citations"
  mkdir "$dir" || { fail "could not stage the caption fixture"; return; }
  if (
    cd "$dir" || exit 1
    cat > report.md <<'MDEOF' &&
---
title: Compound caption citations
pdfmd-options: {kit: 'nulabreport:genchem'}
---

```{=latex}
\chemicals{water}{% Neither } nor [@unread-comment] is part of the caption.
  Caption only [@nist-webbook], with a literal [ and a@b, *tag* and x\_y.}
```

A source in prose [@pubchem].

```{=latex}
\prelabphysical{water[distilled]}
  {\label{tbl:physical}Physical caption [@chemicalbook].}
\prelabhazards{water}{Hazards caption [@fisher-sds].}
\chemicals{water}{Literal [ and a@b, *tag* and x\_y.}
```

| Sample | Value |
|--------|-------|
| Water  | 100   |

Table: Pipe table [@chemicalbook].

# References
MDEOF
    sed '/^A source in prose/,$d' report.md > caption-only.md &&
    "${SPDFMD[@]}" --no-cache --stop-at tex -e lualatex caption-only.md -o caption-only.tex &&
    "${SPDFMD[@]}" --no-cache --no-stamp --no-backup --no-attach-source -e lualatex report.md &&
    pdftotext -layout report.pdf report.txt &&
    python3 - <<'PYEOF'
from pathlib import Path
import re

tex = Path("caption-only.tex").read_text()
assert r"Caption only\textsuperscript" in tex
assert r"\citeproc{ref-nist-webbook}{1}" in tex
assert r"\CSLRightInline{National Institute of Standards" in tex
assert "[@unread-comment]" in tex
assert "[@nist-webbook]" not in tex

text = " ".join(Path("report.txt").read_text(encoding="utf-8").split())
for caption, number in (("Caption only", 1), ("source in prose", 2),
                        ("Physical caption", 3), ("Hazards caption", 4), ("Pipe table", 3)):
    assert re.search(re.escape(caption) + rf"\s*\[{number}\]", text), (caption, number)
assert text.count("[ and a@b, *tag* and x_y") == 2
for entry in ("1. National Institute of Standards and Technology", "2. National Center for Biotechnology Information",
              "3. ChemicalBook", "4. Fisher Scientific"):
    assert entry in text, entry
PYEOF
  ) > "$dir/build.log" 2>&1; then
    pass "compound captions share numbering and references with prose and pipe tables"
  else
    fail "compound caption citations in the pdfmd build"
    tail -30 "$dir/build.log"
  fi
}

section_biochem_parity() {
  echo "== biochemistry PDF and DOCX parity =="
  check_biochem_report biochem-parity "$HERE/tests/biochem-parity.md"
}

section_chem341l_starter() {
  echo "== CHEM341L starter PDF and DOCX =="
  local starter="$HERE/templates/CHEM341L"
  check_biochem_report chem341l-starter "$starter/report.md" "$starter/references.bib"
}

check_biochem_report() {
  local name="$1" source="$2"
  shift 2
  if [ "${#SPDFMD[@]}" -eq 0 ] || ! command -v lualatex >/dev/null || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs pdfmd, LuaLaTeX and Poppler)"
    return
  fi
  local dir="$WORK/$name"
  if ! mkdir "$dir" || ! cp "$source" "$dir/report.md"; then
    fail "could not stage the $name report"
    return
  fi
  if [ "$#" -gt 0 ] && ! cp "$@" "$dir/"; then
    fail "could not stage the $name report inputs"
    return
  fi
  if (
    cd "$dir" || exit 1
    "${SPDFMD[@]}" --no-cache --no-backup --no-stamp --no-attach-source -e lualatex report.md &&
    # the DOCX build uses the kit alone: pdfmd 3.34.581 and later pass the kit's preamble to the Office route
    "${SPDFMD[@]}" --no-cache --no-backup --no-stamp report.md -o report.docx &&
    pdftotext -layout report.pdf report.txt &&
    python3 - "$name" <<'PYEOF'
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def normalise(text):
    return " ".join(text.split())


w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
r = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def paragraph_text(paragraph):
    return normalise("".join(
        " " if node.tag == w + "tab" else (node.text or "")
        for node in paragraph.iter() if node.tag in (w + "tab", w + "t")
    ))


with ZipFile("report.docx") as docx:
    document = ET.fromstring(docx.read("word/document.xml"))
    word_lines = [paragraph_text(p) for p in document.iter(w + "p")]
    reference = document.find(f".//{w}headerReference[@{w}type='default']")
    assert reference is not None, "DOCX has no default running head"
    relationships = ET.fromstring(docx.read("word/_rels/document.xml.rels"))
    target = next(rel.get("Target") for rel in relationships if rel.get("Id") == reference.get(r + "id"))
    header = ET.fromstring(docx.read("word/" + target))
    word_head = header.find(w + "p")
    assert word_head.find(f"{w}pPr/{w}jc").get(w + "val") == "right"

pdf_lines = [normalise(line) for line in Path("report.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
starter = sys.argv[1] == "chem341l-starter"
if starter:
    fields = ("Lab N — Example experiment", "1.1 Purpose:", "2. METHODOLOGY",
              "3. OBSERVATIONS AND RESULTS", "3.1 Observations for each step:",
              "3.2 Example measurements:", "4. DIFFICULTIES AND CHALLENGES",
              "5. DISCUSSION", "6. CONCLUSION", "7. REFERENCES")
else:
    fields = ("Biochemistry parity probe", "1.1 Theory:", "2. METHODS")
for field in ("Name: Example Student ID: TEST-ID", "1. INTRODUCTION", *fields):
    assert field in pdf_lines, (field, pdf_lines)
    assert field in word_lines, (field, word_lines)
head = "CHEM341L Autumn 2099"
# Small-capital text extraction depends on the installed font build.
assert pdf_lines[0].casefold() == head.casefold(), pdf_lines[0]
assert paragraph_text(word_head) == head, paragraph_text(word_head)
if starter:
    for lines in (pdf_lines, word_lines):
        text = " ".join(lines)
        for fragment in ("The reading rose from 0.320 to 0.475, a change of 0.155.",
                         "Example observations during the readings.",
                         "Example Laboratory. (2099)."):
            assert fragment in text, (fragment, text)
        for hidden in ("reading_start", "{ans:3dp}", "Give the reader the background"):
            assert hidden not in text, (hidden, text)
PYEOF
  ) > "$dir/build.log" 2>&1; then
    pass "$name content and layout fields agree in PDF and DOCX"
  else
    fail "$name PDF and DOCX"
    tail -40 "$dir/build.log"
  fi
}

section_chemical_options() {
  echo "== compound table options =="
  if ! command -v lualatex >/dev/null || ! command -v pdftotext >/dev/null; then
    echo "  skip (needs LuaLaTeX and Poppler)"
    return
  fi
  local dir="$WORK/chemical-options"
  if ! mkdir "$dir" || ! cp "$HERE/tests/chemical-options.tex" "$dir/"; then
    fail "could not stage the compound-table fixture"
    return
  fi
  if (
    cd "$dir" || exit 1
    lualatex -recorder -interaction=nonstopmode -halt-on-error chemical-options.tex &&
    pdftotext -layout chemical-options.pdf chemical-options.txt &&
    pdftotext -bbox chemical-options.pdf chemical-options.html &&
    python3 - <<'PYEOF'
from pathlib import Path
from xml.etree import ElementTree as ET

default, roles, empty, decimals, units, combined = (
    page for page in Path("chemical-options.txt").read_text(encoding="utf-8").split("\f") if page.strip()
)
assert default.count("Solubility") == 2 and "Hazards" in default, default
assert roles.count("Titrant role") == roles.count("Solvent role") == 1, roles
assert roles.index("Solvent role") < roles.index("Aqueous form"), roles
assert empty.count("Solubility") == empty.count("Hazards") == 1, empty
assert "42 / 158" in empty and "(dec.)" in empty, empty
assert "g/mol" in decimals and "24–26" in decimals and "slightly soluble" in decimals, decimals
assert "12.34" in units and units.count("mol−1") == units.count("mL−1") == 1, units
assert "g/mol" not in units and "g/mL" not in units and " M" in units, units
assert "158 (dec.)" in combined and combined.count("/") >= 4 and "g/mol" in combined, combined

page = ET.parse("chemical-options.html").findall(".//{*}page")[3]
coords = {word.text: float(word.get("xMin")) for word in page.iterfind(".//{*}word")}
# The mass of Acetanilide has one more digit before the decimal marker.
# The densities have the same number of digits before it.
assert 2 < coords["18.02"] - coords["135.16"] < 10, coords
assert abs(coords["1.000"] - coords["1.219"]) < 1, coords
PYEOF
  ) > "$dir/build.log" 2>&1; then
    pass "compound-table defaults, roles, omitted columns, decimal alignment and shared units"
  else
    fail "compound-table options"
    tail -45 "$dir/build.log"
  fi
}

case "$MODE" in
  table-spans) section_table_spans; exit "$FAILED" ;;
  biochem-parity) section_biochem_parity; exit "$FAILED" ;;
  chem341l-starter) section_chem341l_starter; exit "$FAILED" ;;
  chemical-options) section_chemical_options; exit "$FAILED" ;;
  multicols-tables) section_multicols_tables; exit "$FAILED" ;;
  caption-citations) section_caption_citations; exit "$FAILED" ;;
  wide-tables) section_wide_tables; exit "$FAILED" ;;
esac
section_table_spans
if [ "$MODE" != quick ]; then
  section_biochem_parity
  section_chem341l_starter
  section_multicols_tables
  section_wide_tables
  section_caption_citations
fi
section_chemical_options

cd "$WORK" || exit 2
cp "$PACKAGE/nulabreport.sty" "$META"/{nulabreport.lua,nu-labreport.csl,metadata.yaml} \
   "$LIBRARY"/{chemicals.tex,nulab.bib} "$HERE/templates/preamble.tex" .
cp "$HERE"/tests/LR_sample.md .
cp "$HERE"/tests/LR_sample_plots.md "$HERE"/tests/LR_sample_prelab.md "$HERE"/tests/LR_sample_peer.md .
cp "$HERE"/tests/plots-preamble.tex "$HERE"/tests/prelab-preamble.tex "$HERE"/tests/peer-preamble.tex .
# fixtures for the "v1.5+ features" section below -- reused from examples/
# rather than duplicated (small synthetic data, clearly marked as such in
# each source file's own header comment; see examples/README.md)
cp "$HERE"/examples/tex/{resgent_plain.csv,ch1_plain.csv,titration_demo.csv} .
cp "$HERE"/examples/tex/gc/group1_plain.csv gc_group1_plain.csv
cp "$HERE"/examples/tex/gc/group2_plain.csv gc_group2_plain.csv
# every logo variant, whichever the scheme selects
cp "$PACKAGE"/assets/nu-logo*.pdf "$PACKAGE"/assets/nu-logo*.png . 2>/dev/null

# The sandbox almost certainly lacks STIX Two; fall back so the test is about
# the style, not about fonts. The author's machine keeps STIX Two Text/Math.
# `sed -i SCRIPT file` (no backup-suffix argument) is a GNU-ism: BSD/macOS
# sed treats -i's very next argument as the mandatory backup suffix, so it
# silently swallows the s/// script as that suffix and tries to run the
# FILENAME as a sed script instead ("invalid command code m", from
# "metadata.yaml") -- present since this script was written, only ever
# silently masked on the author's own Mac because it already has real STIX
# fonts installed, so the substitution this line exists to perform never
# actually mattered there. `-i.bak` + `rm` is the portable form (identical
# result on GNU and BSD sed).
sed -i.bak 's/^mainfont:.*/mainfont: "TeX Gyre Termes"/' metadata.yaml && rm -f metadata.yaml.bak
if ! have_font "STIX Two Math"; then
  printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> preamble.tex
  for f in plots-preamble.tex prelab-preamble.tex peer-preamble.tex; do
    printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> "$f"
  done
fi

# pdfmd normally generates this from the front matter's experiment:/group: keys.
printf '\\renewcommand{\\LabExperiment}{9}\n\\renewcommand{\\LabGroup}{1}\n' > hdr.tex

# Which pdfmd this run uses, said once. plot_cache_check.py starts pdfmd itself, from Python, and gets the resolved path below:
# on Windows Python and bash can find different copies of `pdfmd` on PATH, and two versions in one run went unseen.
PC_PDFMD=("${SPDFMD[@]}")
if [ ${#SPDFMD[@]} -gt 0 ]; then
  echo "pdfmd: ${PC_PDFMD[*]} ($("${SPDFMD[@]}" --version 2>&1 | head -1))"
fi
# pdfmd's options, captured once: `pdfmd --help all | grep -q` fails under `pipefail` when the help is longer than the pipe's
# buffer (64 KiB: pdfmd 3.29.26 passed it) and grep -q exits at its first match, so pdfmd dies of SIGPIPE and the option looks absent
PDFMD_HELP=""
if [ ${#SPDFMD[@]} -gt 0 ]; then PDFMD_HELP="$("${SPDFMD[@]}" --help all 2>&1)"; fi
# the reference builds below are plain ones, the cache off (pdfmd >= 3.17.0 has the switch)
NOCACHE=()
if [ ${#SPDFMD[@]} -gt 0 ] && grep -q -- "--no-cache" <<< "$PDFMD_HELP"; then NOCACHE=(--no-cache); fi

# ---- the three slow sections (about 10 of the 14 minutes) -----------------------
# Each lives in its own folder under $WORK and shares nothing with the rest, so by default they run
# in the background from the start, side by side with the fast sections, and their output is
# printed where the section belongs. --serial runs them one after another in place (the old
# behaviour, for debugging); --quick leaves them out (about 3 minutes: the loop for editing
# nulabreport.sty / nulabreport.lua; run the full test before showing anything).
# GNU cp refuses to copy a directory into itself. Stage beside split first.
# shellcheck disable=SC2329  # Used by the indirectly invoked section_parts.
stage_mono() {
  cp -RL "$SP" "$WORK/mono" &&
    rm -rf "$WORK/mono/parts" "$WORK/mono/backup" &&
    mv "$WORK/mono" "$SP/mono"
}

# Called by name from start_slow and finish_slow. Report failure if the check or its output fails.
# shellcheck disable=SC2329,SC2015
section_parts() {
echo
echo "== split-file reports (v1.25.2) =="
# A report cut into parts/ must build to exactly what the same text builds to as
# one file; a part built on its own must come out, under its own name, without
# touching the full PDF; and a mistyped section name must fail, not build the
# wrong thing. Needs pdfmd >= 3.16.0 (parts mode); skipped, not failed, without it.
if [ ${#SPDFMD[@]} -eq 0 ] || ! command -v pdftotext >/dev/null; then
  echo "  skip (needs pdfmd and pdftotext)"
elif ! grep -q -- "--list-parts" <<< "$PDFMD_HELP"; then
  echo "  skip (this pdfmd predates parts mode; needs >= 3.16.0)"
else
  SP="$WORK/split"; mkdir -p "$SP"
  if ! cp -RL "$HERE"/examples/tex/split-report-demo/. "$SP"/ ||
     ! cp "$LIBRARY/chemicals.tex" "$META/nu-labreport.csl" "$SP"/; then
    fail "parts mode: could not copy the split report inputs"
    return 1
  fi
  rm -rf "$SP"/backup "$SP"/parts/backup
  if ! have_font "STIX Two Math"; then
    sed -i.bak 's/^mainfont:.*/mainfont: "TeX Gyre Termes"/' "$SP/metadata.yaml" && rm -f "$SP/metadata.yaml.bak"
    printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> "$SP/preamble.tex"
  fi
  ( cd "$SP" &&
    "${SPDFMD[@]}" report "${NOCACHE[@]}" > full.log 2>&1 && [ -f report.pdf ] && cp report.pdf full.pdf )
  # The same text as one file, with no parts/ beside the scaffold.
  if ! stage_mono; then
    fail "parts mode: could not stage the single-file comparison"
    return 1
  fi
  ( cd "$SP" || exit 1
    { cat report.md; find parts -name "*.md" | sort | while read -r f; do cat "$f"; echo; done; } > mono/report.md
    ( cd mono && "${SPDFMD[@]}" report "${NOCACHE[@]}" > ../mono.log 2>&1 && cp report.pdf ../mono.pdf ) )
  if [ -f "$SP/full.pdf" ]; then
    pass "parts mode: the full report builds"
    pdftotext "$SP/full.pdf" "$SP/full.txt"
    grep -q "(Table 1, Results)" "$SP/full.txt" && ! grep -q "??" "$SP/full.txt" \
      && pass "parts mode: references across parts resolve in the full build" \
      || fail "parts mode: a cross-part reference is unresolved in the full build"
    if [ -f "$SP/mono.pdf" ]; then
      pdftotext "$SP/mono.pdf" "$SP/mono.txt"
      diff -q "$SP/full.txt" "$SP/mono.txt" >/dev/null \
        && pass "parts mode: text identical to the same report written as one file" \
        || fail "parts mode: differs from the single-file build (diff $SP/full.txt $SP/mono.txt)"
    else fail "parts mode: the single-file comparison build failed"; sed -n '1,8p' "$SP/mono.log"; fi
    before="$(cksum < "$SP/report.pdf")"
    ( cd "$SP" && "${SPDFMD[@]}" 'report#discussion' > part.log 2>&1 )
    if [ -f "$SP/report.discussion.pdf" ]; then
      pass "parts mode: report#discussion builds report.discussion.pdf"
      [ "$before" = "$(cksum < "$SP/report.pdf")" ] \
        && pass "parts mode: a partial build leaves report.pdf alone" \
        || fail "parts mode: a partial build overwrote report.pdf"
      # v1.27.10: metadata.yaml says `seed-labels: draft` (pdfmd >= 3.26.0): a part built alone prints the full
      # report's numbers for references into parts left out; `--seed-labels off` brings the ?? back
      pdftotext "$SP/report.discussion.pdf" "$SP/part.txt"
      if grep -q -- "--seed-labels" <<< "$PDFMD_HELP"; then
        ! grep -q "??" "$SP/part.txt" && grep -q "(Table 1, Results)" "$SP/part.txt" \
          && pass "parts mode: a part built alone prints the full report's numbers for the parts left out" \
          || fail "parts mode: ?? or a wrong number in report#discussion for a reference into a part left out"
        ( cd "$SP" && "${SPDFMD[@]}" 'report#discussion' --seed-labels off > off.log 2>&1 )
        pdftotext "$SP/report.discussion.pdf" - | grep -q "??" \
          && pass "parts mode: --seed-labels off prints references into parts left out as ??" \
          || fail "parts mode: expected ?? with --seed-labels off"
      else
        grep -q "??" "$SP/part.txt" \
          && pass "parts mode: references to left-out parts print as ?? (pdfmd < 3.26.0)" \
          || fail "parts mode: expected ?? for references into parts that were left out"
      fi
      # v1.27.6: a part has no cover (form block / title page); the full report keeps its own
      pdftotext -l 1 "$SP/report.pdf" - | grep -q "Experiment No" \
        && ! pdftotext -l 1 "$SP/report.discussion.pdf" - | grep -q "Experiment No" \
        && pass "parts mode: a partial build has no cover, the full report does" \
        || fail "parts mode: the cover is missing from the full report or still on the partial build"
    else fail "parts mode: report#discussion did not build"; sed -n '1,8p' "$SP/part.log"; fi
    # a+b builds both, named in report order whatever order you typed; a bare
    # \input line (no {=latex} fence) works from inside a folder part
    ( cd "$SP" && "${SPDFMD[@]}" 'report#appendix+workup' > plus.log 2>&1 )
    [ -f "$SP/report.workup+appendix.pdf" ] \
      && pass "parts mode: report#appendix+workup builds both, named in report order" \
      || { fail "parts mode: report#appendix+workup did not build report.workup+appendix.pdf"; sed -n '1,8p' "$SP/plus.log"; }
    ( cd "$SP" && "${SPDFMD[@]}" 'report#procedure' > proc.log 2>&1 )
    if [ -f "$SP/report.procedure.pdf" ]; then
      pdftotext "$SP/report.procedure.pdf" "$SP/proc.txt"
      grep -q "pulled in with a bare" "$SP/proc.txt" && grep -q "Figure 1 is defined" "$SP/proc.txt" \
        && pass "parts mode: a bare \\input from a part is typeset, and a folder part resolves its own references" \
        || fail "parts mode: the bare \\input figure or its reference is missing from report.procedure.pdf"
    else fail "parts mode: report#procedure (a folder) did not build"; sed -n '1,8p' "$SP/proc.log"; fi
    ( cd "$SP" && rm -f report.discussion.pdf && "${SPDFMD[@]}" parts/40-discussion.md > path.log 2>&1 )
    [ -f "$SP/report.discussion.pdf" ] \
      && pass "parts mode: naming a part's own path builds it too" \
      || fail "parts mode: building by a part's path failed"
    ( cd "$SP" && "${SPDFMD[@]}" report --section no-such-part > bad.log 2>&1 ) \
      && fail "parts mode: an unknown --section built something" \
      || pass "parts mode: an unknown --section is an error"
    # the cache (pdfmd >= 3.17.0): same text, one pass when warm, no ?? and the
    # right section numbers in a part built alone. Its own cache folder, so the
    # test never touches (or depends on) the user's.
    if grep -q -- "--no-cache" <<< "$PDFMD_HELP"; then
      use_cache_home "$WORK/xdg-cache-checks"      # a cold cache of its own
      ( cd "$SP" && rm -f report.pdf && "${SPDFMD[@]}" report --cache > c1.log 2>&1 \
          && "${SPDFMD[@]}" report --cache -v > c2.log 2>&1 )
      if [ -f "$SP/report.pdf" ]; then
        pdftotext "$SP/report.pdf" "$SP/cache.txt"
        diff -q "$SP/full.txt" "$SP/cache.txt" >/dev/null \
          && pass "cache: the cached build's text is identical to the Pandoc-run build" \
          || fail "cache: text differs from the Pandoc-run build (diff $SP/full.txt $SP/cache.txt)"
        grep -q "1 pass(es)" "$SP/c2.log" \
          && pass "cache: an unchanged document settles in one engine pass" \
          || fail "cache: the second build needed more than one pass"
      else fail "cache: --cache build failed"; sed -n '1,8p' "$SP/c1.log"; fi
      ( cd "$SP" && "${SPDFMD[@]}" 'report#discussion' --cache > c3.log 2>&1 )
      if [ -f "$SP/report.discussion.pdf" ]; then
        pdftotext "$SP/report.discussion.pdf" "$SP/cache-part.txt"
        ! grep -q "??" "$SP/cache-part.txt" && grep -q "(Table 1, Results)" "$SP/cache-part.txt" \
          && pass "cache: a part built alone resolves references into parts left out" \
          || fail "cache: ?? or a missing number in the partial build"
        grep -q "V. DISCUSSION" "$SP/cache-part.txt" \
          && pass "cache: a part built alone keeps its section number from the full build" \
          || fail "cache: the partial build renumbered the section"
      else fail "cache: the partial --cache build failed"; sed -n '1,8p' "$SP/c3.log"; fi
      use_cache_home "$WORK/xdg-cache"
    else echo "  skip (cache checks need pdfmd >= 3.17.0)"; fi
  else fail "parts mode: the full report did not build"; sed -n '1,12p' "$SP/full.log"; fi
fi
}

# shellcheck disable=SC2329  # Called by name from start_slow and finish_slow.
section_templates() {
echo
echo "== templates and snippets (v1.25.3) =="
# The scaffold builds with standalone or inherited settings and gives the same
# text as the checked-in parts sources built under the course config.
if [ ${#SPDFMD[@]} -eq 0 ] || ! command -v pdftotext >/dev/null \
   || ! grep -q -- "--list-parts" <<< "$PDFMD_HELP"; then
  echo "  skip (needs pdfmd with parts and kit support, and pdftotext)"
elif ! have_font "STIX Two Math"; then
  echo "  skip (the templates use the real house fonts, which this machine lacks)"
else
  local course variant source course_dir dest reference
  local tpl="$WORK/tpl"
  local pdfmd_build=("${SPDFMD[@]}" "${NOCACHE[@]}" --no-stamp --no-backup report.md)
  for course in CHEM212L CHEM220L; do
    source="$HERE/templates/$course"
    course_dir="$tpl/$course"
    if ! mkdir -p "$course_dir" || ! cp -R "$source/.pdfmd" "$course_dir/"; then
      fail "could not stage the $course kit settings"
      continue
    fi
    for variant in dummy empty; do
      reference="$course_dir/reference-$variant"
      if [ "$variant" = dummy ]; then
        dest="$course_dir/scaffold-$variant"
      else
        dest="$tpl/$course-standalone-$variant"
      fi
      if cp -R "$source/parts-$variant" "$reference" &&
         bash "$HERE/templates/new-report.sh" "$course" "$variant" "$dest" > "$dest.log" 2>&1 &&
         { { [ "$variant" = dummy ] && [ ! -e "$dest/.pdfmd" ]; } ||
           { [ "$variant" = empty ] && [ -f "$dest/.pdfmd/config.yaml" ]; }; } &&
         (cd "$reference" && "${pdfmd_build[@]}" > build.log 2>&1) &&
         (cd "$dest" && "${pdfmd_build[@]}" > build.log 2>&1) &&
         pdftotext -layout "$reference/report.pdf" "$reference/report.txt" &&
         pdftotext -layout "$dest/report.pdf" "$dest/report.txt" &&
         ! grep -qF '??' "$dest/report.txt" &&
         diff -u "$reference/report.txt" "$dest/report.txt"; then
        pass "template $course $variant builds with the same text from new-report.sh"
      else
        fail "template $course $variant did not match the scaffold (logs in $tpl)"
        for log in "$dest.log" "$reference/build.log" "$dest/build.log"; do
          if [ -f "$log" ]; then tail -8 "$log"; fi
        done
      fi
    done
  done
  # (v1.28.10: "every snippet builds" is checked once, by the plot cache section, whose reference build is
  # the snippets' report; this section built the same report a second time, 105 s)
fi
}

# shellcheck disable=SC2329  # Called by name from start_slow and finish_slow.
section_plotcache() {
echo
echo "== plot cache (v1.26.0) =="
# Whole plot pictures stored as PDFs and reused: the cached build must give the
# same words (to 0.05 bp) and the same pages as pictures as the uncached one, a
# CSV edit must show, and plots that differ only in colour must not share an
# entry. Needs pdfmd >= 3.18.0, LuaLaTeX, the house fonts and pdftotext; it
# builds the snippets' report several times (the independent ones side by side), so it takes a few minutes;
# its reference build is also this suite's check that every snippet builds.
if [ ${#SPDFMD[@]} -eq 0 ] || ! command -v pdftotext >/dev/null || ! command -v pdftoppm >/dev/null \
   || ! grep -q -- "--cache-plots" <<< "$PDFMD_HELP"; then
  echo "  skip (needs pdfmd >= 3.18.0, pdftotext and pdftoppm)"
elif ! have_font "STIX Two Math"; then
  echo "  skip (this machine lacks the house fonts)"
else
  PC="$WORK/plotcache"
  if SNIPPETS_NO_BUILD=1 bash "$HERE/templates/snippets/check.sh" "$PC" > "$PC.log" 2>&1 \
     && python3 "$HERE/tests/plot_cache_check.py" "$PC/r" "${PC_PDFMD[@]}" > "$PC.out" 2>&1
  then cat "$PC.out"; pass "the plot cache gives the same document, and notices changed data"
  else cat "$PC.out" 2>/dev/null; fail "the plot cache check failed (see above; log $PC.log)"; fi
fi
}

SLOW_PIDS=()
# v1.28.10: a slow section whose own stamp is current (smoke-hash.py section-check) is not run: it prints the
# reason where its report belongs. A section that ran, passed something and failed nothing is stamped.
slow_unchanged() {  # slow_unchanged KEY: 0 when the section's inputs are the ones of its last pass
  rm -f "$WORK/skip-$1.msg"
  [ -z "$FORCE" ] && [ -n "$HAVE_SNAP" ] && [ "$MODE" != quick ] || return 1
  python3 "$SMOKE_HASH" section-check "$WORK/inputs.json" "$1" > "$WORK/skip-$1.msg" 2>/dev/null && return 0
  rm -f "$WORK/skip-$1.msg"; return 1
}
slow_record() {     # slow_record KEY OUTPUT-FILE
  [ -n "$HAVE_SNAP" ] && grep -q '^  ok ' "$2" && ! grep -q '^  FAIL' "$2" \
    && python3 "$SMOKE_HASH" section-record "$WORK/inputs.json" "$1"
  return 0
}
start_slow() {      # start_slow NAME FUNCTION KEY
  if [ "$MODE" = parallel ]; then
    if slow_unchanged "$3"; then return; fi
    ( "$2" ) > "$WORK/slow-$1.out" 2>&1 &
    SLOW_PIDS+=("$1:$!")
  fi
}
finish_slow() {     # finish_slow NAME FUNCTION KEY: at the section's place in the report
  if [ "$MODE" != quick ] && [ -f "$WORK/skip-$3.msg" ]; then
    echo; echo "== $1 =="; echo "  skip ($(cat "$WORK/skip-$3.msg"))"; return
  fi
  case "$MODE" in
    quick)    echo; echo "== $1 =="; echo "  skip (--quick)" ;;
    serial)   if slow_unchanged "$3"; then echo; echo "== $1 =="; echo "  skip ($(cat "$WORK/skip-$3.msg"))"
              else "$2" 2>&1 | tee "$WORK/slow-$1.out"; slow_record "$3" "$WORK/slow-$1.out"; fi ;;
    parallel) for entry in "${SLOW_PIDS[@]}"; do
                if [ "${entry%%:*}" = "$1" ]; then
                  wait "${entry#*:}"; cat "$WORK/slow-$1.out"; slow_record "$3" "$WORK/slow-$1.out"
                fi
              done ;;
  esac
}

if [ "$MODE" = parallel ]; then
  start_slow "split-file reports" section_parts parts
  start_slow "templates and snippets" section_templates templates
  start_slow "plot cache" section_plotcache plotcache
fi

echo "== genchem-metadata.yaml (v1.28.18) =="
if python3 "$HERE/scripts/make-genchem-metadata.py" --check > "$WORK/genchem-meta.out" 2>&1; then
  pass "genchem-metadata.yaml is what metadata.yaml generates"
else
  cat "$WORK/genchem-meta.out"
  fail "genchem-metadata.yaml is out of date: edit metadata.yaml, then run python3 scripts/make-genchem-metadata.py"
fi
echo

# Slides use Beamer tabulars and the report citation colour.
echo "== slides, pres mode (v1.33.0) =="
if [ ${#SPDFMD[@]} -eq 0 ]; then
  echo "  skip the deck (no pdfmd)"
elif ! have_font "STIX Two Text"; then
  echo "  skip the deck (no STIX Two Text, which the pres mode names)"
else
  mkdir -p "$WORK/pres"
  cp "$HERE/templates/pres/slides.md" "$WORK/pres/"
  if ( cd "$WORK/pres" && "${SPDFMD[@]}" "${NOCACHE[@]}" slides.md > build.log 2>&1 ); then
    pass "templates/pres/slides.md builds with the kit mode nulabreport:pres"
    pages="$(pdfinfo "$WORK/pres/slides.pdf" 2>/dev/null | awk '/^Pages:/ {print $2}')"
    if [ "$pages" = 6 ]; then pass "the template deck has 6 pages"
    else fail "the template deck has ${pages:-no} pages, not 6"; fi
    if pdffonts "$WORK/pres/slides.pdf" 2>/dev/null | grep 'STIXTwoText-Bold' | grep -q ' yes '; then
      pass "STIX Two Text Bold is embedded in the deck"
    else fail "STIX Two Text Bold is not embedded in the deck"; fi
    hazards="$(pdftotext -f 5 -l 5 -layout "$WORK/pres/slides.pdf" - 2>/dev/null)"
    if grep -Fq 'Ethanol (95%)' <<< "$hazards" && grep -Fq 'Highly flammable' <<< "$hazards"; then
      pass "the hazards slide shows the library's ethanol name and hazard text"
    else fail "the hazards slide (page 5) is missing the library's ethanol name or hazard text"; fi
    if pdftotext -f 6 -l 6 "$WORK/pres/slides.pdf" - 2>/dev/null | grep -q 'Palleros'; then
      pass "the references slide lists the cited source"
    else fail "the references slide (page 6) does not list Palleros"; fi
    if ( cd "$WORK/pres" && "${SPDFMD[@]}" "${NOCACHE[@]}" --stop-at tex slides.md -o slides.tex > tex.log 2>&1 ); then
      if grep -q 'longtable' "$WORK/pres/slides.tex"; then fail "a slide table came out as a longtable"
      else pass "a slide table is a tabular, not a longtable"; fi
    else
      fail "the template deck's --stop-at tex failed (see $WORK/pres/tex.log)"
    fi
  else
    sed -n '1,12p' "$WORK/pres/build.log"
    fail "templates/pres/slides.md does not build"
  fi
fi
echo

# Build the same synthetic fixture with the default and a folder-level look.
echo "== PHYS161 PDF and DOCX looks =="
if [ ${#SPDFMD[@]} -eq 0 ]; then
  echo "  skip (needs pdfmd)"
else
  need_py PHYS161 pdfplumber
  if "${SPDFMD[@]}" --kits nulabreport > "$WORK/phys-kit.out" 2>&1 \
     && grep -Eq 'mode +phys \(161, phys161, phys161l\)' "$WORK/phys-kit.out"; then
    pass "kit lists phys and its aliases"
  else
    cat "$WORK/phys-kit.out"
    fail "could not find the PHYS161 kit mode"
  fi
  if grep -Eq 'helper +.*nulabreport\.kit \(kit blocks: latex-keys, picture-cache[,)]' "$WORK/phys-kit.out"; then
    pass "kit supplies the front-matter and picture-cache helper blocks"
  else
    cat "$WORK/phys-kit.out"
    fail "could not find the folded helper blocks in the kit"
  fi
  ORGCHEM="$WORK/orgchem-cover"
  mkdir -p "$ORGCHEM"
  cp -R "$HERE/templates/CHEM212L/report.md" "$HERE/templates/CHEM212L/.pdfmd" "$ORGCHEM/"
  if (cd "$ORGCHEM" &&
      "${SPDFMD[@]}" "${NOCACHE[@]}" --no-stamp --no-backup report.md -o report.pdf) \
      > "$ORGCHEM/build.log" 2>&1; then
    pass "orgchem kit produces the reference title page for the PHYS161 check"
  else
    cat "$ORGCHEM/build.log"
    fail "orgchem reference title page build"
  fi
  for look in latex word; do
    PHYS="$WORK/phys-$look"
    mkdir -p "$PHYS/.pdfmd"
    cp "$HERE"/tests/phys-sample/{report.md,references.bib,range.png} "$PHYS/"
    if [ "$look" = word ]; then printf 'look: word\n' > "$PHYS/.pdfmd/metadata.yaml"; fi
    if (cd "$PHYS" &&
        "${SPDFMD[@]}" "${NOCACHE[@]}" --no-stamp --no-backup report.md -o report.pdf &&
        "${SPDFMD[@]}" --no-stamp --no-backup report.md --to docx -o report.docx) > "$PHYS/build.log" 2>&1 \
       && python3 "$HERE/tests/check_phys.py" "$PHYS" "$look" "$ORGCHEM/report.pdf"; then
      pass "PHYS161 $look cover placement, headings, fonts, frame and IEEE references in PDF and DOCX"
    else
      cat "$PHYS/build.log"
      fail "PHYS161 $look build or output check"
    fi
  done
fi
echo

# irspec scan on synthetic pages (v1.31.1). A detected paper box under --min-paper-frac of the frame (a strong
# shadow once gave a 9-pixel-high box and a 3 KB JPEG, silently) is named on stderr and the whole frame is used; a page
# on a desk keeps its box. --flatten (v1.31.2; its levels are options since v1.31.4) is checked below. Seconds, so
# --quick runs it too.
echo "== irspec scan (paper detection and flattening) =="
if [ ${#IRSPEC[@]} -eq 0 ]; then
  echo "  skip (needs irspec)"
else
need_py scan_clean PIL numpy
if python3 - "$WORK" <<'PY' > "$WORK/sc-make.out" 2>&1
import sys, numpy as np
from PIL import Image
w = sys.argv[1]
a = np.full((800, 1000), 80, np.uint8)
a[500:535, :] = 235                       # one bright band: the only sustained bright run, taken for the page
Image.fromarray(a).convert("RGB").save(w + "/sc-tiny.png")
a = np.full((800, 1000), 60, np.uint8)
a[80:740, 120:900] = 235                  # a page on a dark desk, 64 % of the frame, with lines of text
for y in range(150, 700, 30):
    a[y:y + 6, 180:840] = 30
Image.fromarray(a).convert("RGB").save(w + "/sc-page.png")
PY
then
  "${IRSPEC[@]}" scan "$WORK/sc-tiny.png" --no-png "$WORK/sc-tiny.jpg" > "$WORK/sc-tiny.out" 2> "$WORK/sc-tiny.err"
  if grep -qF "the paper box 10,508,989,526 covers 2.2 %" "$WORK/sc-tiny.err" && grep -qF "bbox=0,0,1000,800 " "$WORK/sc-tiny.out"
  then pass "scan_clean: an 18-row paper box (2.2 % of the frame) is named in a warning and the whole frame used"
  else fail "scan_clean: the tiny box was not caught: $(cat "$WORK/sc-tiny.out" "$WORK/sc-tiny.err" | tr '\n' ' ')"; fi
  "${IRSPEC[@]}" scan "$WORK/sc-tiny.png" --no-png "$WORK/sc-tiny0.jpg" --min-paper-frac 0 > "$WORK/sc-tiny0.out" 2> "$WORK/sc-tiny0.err"
  if [ ! -s "$WORK/sc-tiny0.err" ] && grep -qF "bbox=10,508,989,526 " "$WORK/sc-tiny0.out"
  then pass "scan_clean --min-paper-frac 0: the check is off (the box is kept, no warning)"
  else fail "scan_clean --min-paper-frac 0 did not keep the box: $(cat "$WORK/sc-tiny0.out" "$WORK/sc-tiny0.err" | tr '\n' ' ')"; fi
  "${IRSPEC[@]}" scan "$WORK/sc-page.png" --no-png "$WORK/sc-page.jpg" > "$WORK/sc-page.out" 2> "$WORK/sc-page.err"
  if [ ! -s "$WORK/sc-page.err" ] && grep -qF "bbox=130,88,889,731 " "$WORK/sc-page.out"
  then pass "scan_clean: a page on a desk keeps its box, no warning"
  else fail "scan_clean: the page's box changed: $(cat "$WORK/sc-page.out" "$WORK/sc-page.err" | tr '\n' ' ')"; fi
  "${IRSPEC[@]}" scan "$WORK/sc-page.png" --no-png "$WORK/sc-page-flat.jpg" --flatten > "$WORK/sc-flat-cli.out" 2>&1
  if grep -qF "bbox=130,88,889,731 " "$WORK/sc-flat-cli.out" && grep -qF "(flattened)" "$WORK/sc-flat-cli.out"
  then pass "scan_clean --flatten runs (same box, says it flattened)"
  else fail "scan_clean --flatten: $(tr '\n' ' ' < "$WORK/sc-flat-cli.out")"; fi
  # v1.31.4: the levels are options; the defaults spelled out give the same bytes, another value reaches the output,
  # and a value out of range is refused before anything is written
  "${IRSPEC[@]}" scan "$WORK/sc-page.png" --no-png "$WORK/sc-page-flat-dflt.jpg" --flatten --flatten-scale 4 --flatten-floor 60 \
    --flatten-black 0.12 --flatten-white 0.92 --flatten-gamma 1.15 > /dev/null 2>&1
  "${IRSPEC[@]}" scan "$WORK/sc-page.png" --no-png "$WORK/sc-page-flat-g3.jpg" --flatten --flatten-gamma 3 > /dev/null 2>&1
  "${IRSPEC[@]}" scan "$WORK/sc-page.png" --no-png "$WORK/sc-page-flat-bad.jpg" --flatten --flatten-black 0.5 --flatten-white 0.4 \
    > "$WORK/sc-flat-bad.out" 2>&1
  sc_bad=$?
  if cmp -s "$WORK/sc-page-flat.jpg" "$WORK/sc-page-flat-dflt.jpg" && [ -s "$WORK/sc-page-flat-g3.jpg" ] \
     && ! cmp -s "$WORK/sc-page-flat.jpg" "$WORK/sc-page-flat-g3.jpg" \
     && [ "$sc_bad" = 2 ] && [ ! -e "$WORK/sc-page-flat-bad.jpg" ] && grep -qF "0 <= black < white <= 1" "$WORK/sc-flat-bad.out"
  then pass "scan_clean --flatten-*: the defaults spelled out change nothing, --flatten-gamma 3 does, black above white is refused (exit 2)"
  else fail "scan_clean --flatten-* options (bad values exit $sc_bad): $(tr '\n' ' ' < "$WORK/sc-flat-bad.out")"; fi
else
  fail "scan_clean: the synthetic pages could not be made"; tail -3 "$WORK/sc-make.out"
fi
# --flatten (v1.31.2): a page whose paper falls from 235 to 105 under a shadow, with lines of ink at 35 % of the paper
# under them. The global autocontrast (the default) leaves the shadowed paper dark grey (~88) and its ink black;
# flatten_paper() must make paper white on both sides and keep the ink dark.
if python3 - <<'PY' > "$WORK/sc-flat.out" 2>&1
import sys, numpy as np
from PIL import Image, ImageOps
from irspec import scan_clean as sc
h, w = 800, 1000
x = np.linspace(0, 1, w)
a = np.tile(235 - 130 * np.clip((x - 0.4) / 0.4, 0, 1), (h, 1))
ink = np.zeros((h, w), bool)
for y in range(60, 760, 28):
    ink[y:y + 5, 40:960] = True
a[ink] *= 0.35
im = Image.fromarray(a.astype(np.uint8)).convert("RGB")
pap, ik = np.zeros((h, w), bool), np.zeros((h, w), bool)
for y in range(60, 740, 28):
    pap[y + 12:y + 18, :] = True                  # paper well between two lines
    ik[y + 1:y + 4, :] = True                     # the middle of a line
ok = True
for name, conv in (("autocontrast", lambda i: ImageOps.autocontrast(i, cutoff=1)), ("flatten", sc.flatten_paper)):
    f = np.array(conv(im).convert("L"), float)
    for side, cols in (("light", slice(100, 350)), ("shadow", slice(850, 950))):
        m = np.zeros((h, w), bool); m[:, cols] = True
        p, k = f[m & pap].mean(), f[m & ik].mean()
        print(f"{name} {side}: paper {p:.0f} ink {k:.0f}")
        if name == "flatten":
            ok &= p >= 240 and k <= 100
        elif side == "shadow":
            ok &= p < 150                         # the fixture still shows the problem
sys.exit(0 if ok else 1)
PY
then pass "scan_clean --flatten: shadowed paper prints white and its ink dark ($(sed -n 's/^flatten shadow: //p' "$WORK/sc-flat.out"); autocontrast: $(sed -n 's/^autocontrast shadow: //p' "$WORK/sc-flat.out"))"
else fail "scan_clean flatten_paper: $(tr '\n' ';' < "$WORK/sc-flat.out")"; fi
fi
echo

# irspec gel and \gelfigure (v1.31.38) on the demo's SYNTHETIC gels (examples/tex/gel-demo/make_gel.py: every
# band planted on one log10(kDa)-vs-Rf line, set into a white bench at a slight perspective). The tool must number the
# lanes from the lattice (lane 3 is empty, so the loaded ones are 1, 2, 4, 5), assign the ladder from the two
# blue-channel reference bands, and give back the planted masses; the mirrored gel's marks go to the right (x = 1).
# \gelfigure: one build with the right, left and full placements and a missing label file. Every lane and mark label
# must be in the text (the numbers on the page = the label rows), each caption where its placement puts it, and the
# missing file a warning, not an error. Seconds plus one lualatex run, so --quick runs it too.
echo "== irspec gel and \\gelfigure =="
if [ ${#IRSPEC[@]} -eq 0 ]; then
  echo "  skip (needs irspec)"
else
need_py gel_tool PIL numpy scipy
GD="$HERE/examples/tex/gel-demo"
gel_ok=1
for side in left right; do
  mkdir -p "$WORK/gel-$side"
  if [ "$side" = right ]; then gmirror=(--mirror); else gmirror=(); fi
  if python3 "$GD/make_gel.py" "$WORK/gel-$side/photo.jpg" "${gmirror[@]}" \
     && cp "$GD/gel-$side.json" "$WORK/gel-$side/gel.json" \
     && "${IRSPEC[@]}" gel all "$WORK/gel-$side/gel.json" > "$WORK/gel-$side/run.out" 2>&1
  then :
  else gel_ok=0; fail "irspec gel ($side): $(tail -3 "$WORK/gel-$side/run.out" 2>/dev/null | tr '\n' ' ')"; fi
done
if [ "$gel_ok" = 1 ]; then
  if grep -q 'humps are lanes 1, 2, 4, 5;' "$WORK/gel-left/run.out" && grep -q 'humps are lanes 2, 3, 5, 6;' "$WORK/gel-right/run.out"
  then pass "irspec gel numbers the loaded lanes from the lattice (1, 2, 4, 5; mirrored 2, 3, 5, 6), empty lanes skipped"
  else fail "irspec gel lane numbering: $(grep -h 'humps are' "$WORK"/gel-*/run.out | tr '\n' ' ')"; fi
  for side in left right; do
    if [ "$side" = right ]; then gmirror=(--mirror); else gmirror=(); fi
    python3 "$GD/make_gel.py" --planted "${gmirror[@]}" > "$WORK/gel-$side/planted.json"
    if python3 - "$WORK/gel-$side" > "$WORK/gel-$side/check.out" 2>&1 <<'PY'
import csv, json, sys
d = sys.argv[1]
planted = json.load(open(d + "/planted.json"))
cfg = json.load(open(d + "/gel.json"))
assign = cfg["ladder"]["assign"]
est = [r for r in csv.DictReader(open(d + "/estimates.csv")) if r["at_front"] == "0"]
worst = 0.0
for lane, masses in planted.items():
    got = [float(r["est_kDa"]) for r in est if r["lane"] == lane]
    for m in masses:
        e = min(got, key=lambda g: abs(g - m))
        worst = max(worst, abs(e - m) / m)
r2 = [l for l in open(d + "/calibration.csv") if l.startswith("# fit")][0]
marks = [r for r in csv.DictReader(open(d + "/gel_labels.csv")) if r["kind"] == "mark"]
ok = (sorted(float(k) for k in assign) == sorted([245, 180, 135, 100, 75, 63, 48, 35, 25])
      and worst < 0.01 and len(marks) == 9)
print(f"assigned {sorted(assign, key=float, reverse=True)}; worst error {100 * worst:.2f} %; {len(marks)} marks "
      f"at x {sorted({m['x'] for m in marks})}; {r2.strip()}")
sys.exit(0 if ok else 1)
PY
    then pass "irspec gel ($side): ladder 245-25 kDa assigned, planted masses back within 1 % ($(cat "$WORK/gel-$side/check.out"))"
    else fail "irspec gel ($side): $(tr '\n' ' ' < "$WORK/gel-$side/check.out")"; fi
  done
  if grep -q '^mark,1.0000,' "$WORK/gel-right/gel_labels.csv" && ! grep -q '^mark,0.0000,' "$WORK/gel-right/gel_labels.csv" \
     && grep -q '^mark,0.0000,' "$WORK/gel-left/gel_labels.csv"
  then pass "irspec gel: a ladder in the right half gets its marks at x = 1, one in the left half at x = 0"
  else fail "irspec gel: marks on the wrong side"; fi
  for side in left right; do mkdir -p "$WORK/gf/$side"; cp "$WORK/gel-$side/gel.png" "$WORK/gel-$side/gel_labels.csv" "$WORK/gf/$side/"; done
  gwords="Words beside the figure that wrap around it and run on past it, again and again."
  {
    printf '%s\n' '\documentclass{article}\usepackage[qca]{nulabreport}\labsetup{furniture=false}\pagestyle{empty}' \
      '\begin{document}' '\gelfigure[width=0.35\linewidth]{left/gel.png}{CAPA}'
    for _ in 1 2 3 4 5 6 7 8; do printf '%s ' "$gwords"; done
    printf '\n\n%s\n' '\gelfigure[place=l,width=0.3\linewidth]{right/gel.png}{CAPB}'
    for _ in 1 2 3 4 5 6 7 8; do printf '%s ' "$gwords"; done
    printf '\n\n%s\n%s\n%s\n' '\gelfigure[place=full,width=0.5\linewidth]{left/gel.png}{CAPC}' \
      '\gelfigure[place=full,labels=none.csv]{left/gel.png}{CAPD}' '\end{document}'
  } > "$WORK/gf/gf.tex"
  if (cd "$WORK/gf" && TEXINPUTS="$(texinputs_for "$WORK")" lualatex -interaction=nonstopmode -halt-on-error gf.tex > gf.txt 2>&1); then
    nimg=$(pdfimages -list "$WORK/gf/gf.pdf" | awk 'NR > 2' | wc -l | tr -d ' ')
    # numbers on the page: every lane and mark label of three labelled figures (15 rows each), nothing else;
    # a caption is centred under its figure, so the right one starts past the middle of the page (306 pt on
    # letter paper) and the left one before it
    nnum=$(pdftotext -raw "$WORK/gf/gf.pdf" - | tr -s '[:space:]' '\n' | grep -cE '^[0-9]+$' || true)
    nrows=$(( 2 * $(grep -cE '^(lane|mark),' "$WORK/gf/left/gel_labels.csv") + $(grep -cE '^(lane|mark),' "$WORK/gf/right/gel_labels.csv") ))
    pdftotext -bbox "$WORK/gf/gf.pdf" "$WORK/gf/gf-bbox.html"
    capx() { sed -n "s/.*xMin=\"\([0-9.]*\)\".*>$1<.*/\1/p" "$WORK/gf/gf-bbox.html" | head -1; }
    xa=$(capx CAPA); xb=$(capx CAPB)
    if [ "$nimg" = 4 ] && [ "$nnum" = "$nrows" ] && grep -q 'no label file' "$WORK/gf/gf.log" \
       && [ -n "$xa" ] && [ -n "$xb" ] && awk -v a="$xa" -v b="$xb" 'BEGIN { exit !(a > 306 && b < 306) }'
    then pass "\\gelfigure: 4 images, all $nrows lane/mark labels typeset, right/left captions at x $xa/$xb pt, a missing label file only warns"
    else fail "\\gelfigure: $nimg images (want 4), $nnum numbers (want $nrows), captions at x '$xa'/'$xb', warning: $(grep -c 'no label file' "$WORK/gf/gf.log")"; fi
  else fail "\\gelfigure test document did not build"; sed -n '/^!/,+6p' "$WORK/gf/gf.log" | head -12; fi
fi
fi
echo

# A side figure taller than the prose beside it (v1.31.39): the table or [H] figure that follows starts BELOW it
# instead of being set across it, the paragraph after the table is full width again, and the log says how many
# lines were left blank (\LabEndWrap). And a grid table (`tablestyle: grid`) split across pages repeats its header
# WITH the rule above it. Positions from pdftotext -bbox, the rule from pdfplumber. TEXINPUTS points at $WORK, so
# a build in a subfolder still reads the package copied there, not the installed one. Seconds, so --quick runs it.
echo "== side figure before a table; split grid table (v1.31.39) =="
need_py "split grid table" pdfplumber
mkdir -p "$WORK/wrap"
wtext="Prose after the table runs across the full width of the text again, past the figure."
{
  printf '%s\n' '\documentclass{article}\usepackage{nulabreport}\labsetup{furniture=false,scanheight=1.4in}\pagestyle{empty}' \
    '\begin{document}' \
    '\begin{sidefigure}{r}{auto}\rule{1.8in}{2.6in}\caption{CAPX}\end{sidefigure}' \
    'Two short lines of prose beside the figure, which is much taller than they are, so that it still hangs below them.' '' \
    '\begin{labtabular}{|l|l|}TBLTOP & cell \\ \hline\end{labtabular}' ''
  for _ in 1 2 3 4 5 6; do printf '%s ' "$wtext"; done
  printf '\n\n%s\n%s\n' '\newpage' '\begin{sidefigure}{r}{auto}\rule{1.8in}{2.6in}\caption{CAPY}\end{sidefigure}'
  printf '%s\n\n' 'Two short lines of prose beside the second figure, which is again much taller than they are.'
  printf '%s\n%s\n' '\LabScanFigure{example-image}[CAPH]' '\end{document}'
} > "$WORK/wrap/wrap.tex"
if (cd "$WORK/wrap" && TEXINPUTS="$(texinputs_for "$WORK")" lualatex -interaction=nonstopmode -halt-on-error wrap.tex > wrap.txt 2>&1); then
  pdftotext -bbox "$WORK/wrap/wrap.pdf" "$WORK/wrap/wrap.html"
  if python3 - "$WORK/wrap/wrap.html" > "$WORK/wrap/check.out" 2>&1 <<'PY'
import re, sys
pages = open(sys.argv[1]).read().split("<page ")[1:]
def words(page):
    return [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in
            re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', page)]
def one(ws, text):
    hit = [w for w in ws if w[4] == text]
    return hit[0] if hit else None
p1, p2 = words(pages[0]), words(pages[1])
capx, top, capy, caph = one(p1, "CAPX"), one(p1, "TBLTOP"), one(p2, "CAPY"), one(p2, "CAPH")
after = [w for w in p1 if top and w[1] > top[3]]
reach = max((w[2] for w in after), default=0)
ok = (capx and top and capy and caph and top[1] > capx[3] and reach > capx[0]
      and caph[1] - capy[3] > 1.4 * 72)
print(f"table top {top and top[1]:.1f} below caption bottom {capx and capx[3]:.1f}; prose after it reaches x {reach:.1f} "
      f"(figure caption starts at {capx and capx[0]:.1f}); [H] scan caption {caph and caph[1] - capy[3]:.1f} pt below the side caption")
sys.exit(0 if ok else 1)
PY
  then pass "a table or [H] figure after a side figure taller than its prose starts below it ($(cat "$WORK/wrap/check.out"))"
  else fail "side figure before a table: $(tr '\n' ' ' < "$WORK/wrap/check.out")"; fi
  nwarn=$(grep -c 'A table or figure comes' "$WORK/wrap/wrap.log" || true)
  if [ "$nwarn" = 2 ]; then pass "the log says twice how many lines were left blank beside the figure"
  else fail "$nwarn warnings about the lines left blank (want 2)"; fi
else fail "side-figure test document did not build"; sed -n '/^!/,+6p' "$WORK/wrap/wrap.log" | head -12; fi

{ printf -- '---\ntitle: T\n---\n\n| HEADA | HEADB |\n|---|---|\n'
  for i in $(seq 1 70); do printf '| row %d | x |\n' "$i"; done
  printf '\nTable: Long. {#tbl:long}\n'; } > "$WORK/wrap/split.md"
if (cd "$WORK" && TEXINPUTS="$(texinputs_for "$WORK")" pandoc wrap/split.md -M tablestyle=grid --lua-filter=nulabreport.lua --metadata-file=metadata.yaml \
     --include-in-header=preamble.tex --include-in-header=hdr.tex --pdf-engine=lualatex \
     -o wrap/split.pdf > wrap/split.txt 2>&1); then
  if python3 - "$WORK/wrap" > "$WORK/wrap/split.out" 2>&1 <<'PY'
import sys
import pdfplumber
pdf = pdfplumber.open(sys.argv[1] + "/split.pdf")
if len(pdf.pages) < 2:
    print(f"{len(pdf.pages)} page(s), the table did not split"); sys.exit(1)
p = pdf.pages[1]
ws = {w["text"]: w for w in p.extract_words()}
a, b = ws.get("HEADA"), ws.get("HEADB")
if not (a and b):
    print("no repeated header on page 2"); sys.exit(1)
# a horizontal rule spanning both header cells, in the 15 pt above the header text
rules = [r for r in p.rects + p.lines if r["height"] < 2 and r["x0"] <= a["x0"] and r["x1"] >= b["x1"]
         and a["top"] - 15 < r["top"] < a["top"]]
print(f"{len(pdf.pages)} pages; page 2 header at y {a['top']:.1f} pt, rule above it: "
      + (f"at y {rules[0]['top']:.1f}" if rules else "none"))
sys.exit(0 if rules else 1)
PY
  then pass "a grid table split across pages repeats its header with the rule above it ($(cat "$WORK/wrap/split.out"))"
  else fail "split grid table: $(tr '\n' ' ' < "$WORK/wrap/split.out")"; fi
else fail "split grid table did not build"; tail -12 "$WORK/wrap/split.txt"; fi
echo

# v1.32.0. A markdown table that comes while a side figure still hangs waits for the next paragraph,
# which fills the lines beside the figure, and a heading after it stops the wait (the table is placed
# before the heading); a grid table split across pages leaves at least two rows on each page; headings
# directly above a grid table move to the next page with it, and stay put when there is room. Word
# positions from pdftotext -bbox; the documents are converted once by pandoc with the filter, then
# compiled with the space before the table in steps. Each check fails on v1.31.39's files. Under a minute.
echo "== tables beside a side figure, grid table rows and headings (v1.32.0) =="
mkdir -p "$WORK/v132"
# words: python3 words.py PDF -> "TEXT page x0 top x1 bottom" per word
cat > "$WORK/v132/words.py" <<'PY'
import re, subprocess, sys
html = subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-bbox", sys.argv[1], "-"], capture_output=True, encoding="utf-8").stdout
for n, page in enumerate(html.split("<page ")[1:], 1):
    for a, b, c, d, t in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', page):
        print(t.rstrip(':'), n, a, b, c, d)
PY
v132_md() { # md NAME: build $WORK/v132/NAME.md to NAME.tex (standalone) with the filter, as a report is built
  (cd "$WORK" && pandoc "v132/$1.md" -s -M tablestyle=grid --lua-filter=nulabreport.lua --metadata-file=metadata.yaml \
     --include-in-header=preamble.tex --include-in-header=hdr.tex -o "v132/$1.tex" 2> "v132/$1.pandoc.txt")
}
v132_tex() { # tex NAME: lualatex it in $WORK/v132, reading the package copy in $WORK
  (cd "$WORK/v132" && TEXINPUTS="$(texinputs_for "$WORK")" lualatex -interaction=nonstopmode -halt-on-error "$1.tex" > "$1.out" 2>&1)
}
filler="Words beside the figure that wrap around it and run on, again and again, line after line."

# 1. A table that comes while a side figure still hangs waits for the next paragraph (BBB), and a
#    heading stops the wait: the table before it is placed, below the figure, before the heading.
{ printf -- '---\ntitle: T\n---\n\n'
  printf '%s\n\n' '```{=latex}' '\begin{sidefigure}{r}{auto}\rule{1.8in}{2.4in}\caption{CAPW}\end{sidefigure}' '```'
  printf 'AAA two short lines beside the figure, which is much taller than they are.\n\n'
  printf '| HW1 | HW2 |\n|---|---|\n| WROW | x |\n\nTable: TCAPW.\n\nBBB '
  for _ in 1 2 3 4 5 6 7 8 9 10; do printf '%s ' "$filler"; done
  # shellcheck disable=SC2016  # the backticks are a markdown fence, not a command
  printf '\n\n```{=latex}\n\\newpage\n```\n\n'
  printf '%s\n\n' '```{=latex}' '\begin{sidefigure}{r}{auto}\rule{1.8in}{2.4in}\caption{CAPZ}\end{sidefigure}' '```'
  printf 'DDD two short lines beside the figure, which is much taller than they are.\n\n'
  printf '| HZ1 | HZ2 |\n|---|---|\n| ZROW | x |\n\nTable: TCAPZ.\n\n## HEADZ\n\nAfter the heading.\n'
} > "$WORK/v132/wait.md"
if v132_md wait && v132_tex wait; then
  python3 "$WORK/v132/words.py" "$WORK/v132/wait.pdf" > "$WORK/v132/wait.words"
  if python3 - "$WORK/v132/wait.words" > "$WORK/v132/wait.check" 2>&1 <<'PY'
import sys
w = {}
for line in open(sys.argv[1]):
    t, p, a, b, c, d = line.split()
    w.setdefault(t, (int(p), float(a), float(b), float(c), float(d)))
need = ["CAPW", "BBB", "WROW", "CAPZ", "ZROW", "HEADZ"]
miss = [k for k in need if k not in w]
if miss:
    print("missing words:", miss); sys.exit(1)
key = lambda k: (w[k][0], w[k][2])            # (page, top)
ok1 = key("BBB") < key("WROW") and w["WROW"][0] == w["CAPW"][0] and w["WROW"][2] > w["CAPW"][4]
ok2 = key("ZROW") < key("HEADZ") and w["ZROW"][2] > w["CAPZ"][4]
print(f"BBB at {key('BBB')}, table row at {key('WROW')} (figure caption bottom {w['CAPW'][4]:.1f}); "
      f"second table row at {key('ZROW')}, heading at {key('HEADZ')}")
sys.exit(0 if ok1 and ok2 else 1)
PY
  then pass "a table beside a hanging side figure waits for the next paragraph, and is placed before a heading ($(cat "$WORK/v132/wait.check"))"
  else fail "waiting table: $(tr '\n' ' ' < "$WORK/v132/wait.check")"; fi
else fail "waiting-table document did not build"; tail -5 "$WORK/v132/wait.pandoc.txt" "$WORK/v132/wait.out"; fi

# 2. A 6-row grid table pushed down the page in steps never leaves one row alone on either page.
# 3. Headings directly above a grid table go to the next page with it, and stay where they are
#    when there is room.
# shellcheck disable=SC2016  # the backticks are a markdown fence, not a command
{ printf -- '---\ntitle: T\n---\n\n```{=latex}\n\\vspace*{VSPACEX\\textheight}\n```\n\n'
  printf '| RH1 | RH2 |\n|---|---|\n'
  for i in 1 2 3 4 5 6; do printf '| R%d | x |\n' "$i"; done
  printf '\nTable: Six rows.\n'; } > "$WORK/v132/rows.md"
# shellcheck disable=SC2016  # the backticks are a markdown fence, not a command
{ printf -- '---\ntitle: T\n---\n\nSTART\n\n```{=latex}\n\\vspace*{VSPACEX\\textheight}\n```\n\n# HEADA\n\n## HEADK\n\n'
  printf '| KH1 | KH2 |\n|---|---|\n| K1 %s | x |\n' "$filler $filler $filler"
  for i in 2 3 4 5 6; do printf '| K%d | x |\n' "$i"; done
  printf '\nTable: After headings.\n'; } > "$WORK/v132/head.md"
if v132_md rows && v132_md head; then
  rows_bad=""; head_bad=""; nrun=0
  for x in 0.72 0.75 0.78 0.81 0.84 0.87; do
    for d in rows head; do
      sed "s/VSPACEX/$x/" "$WORK/v132/$d.tex" > "$WORK/v132/$d-$x.tex"
      v132_tex "$d-$x" || { [ $d = rows ] && rows_bad="$rows_bad $x:build" || head_bad="$head_bad $x:build"; continue; }
      python3 "$WORK/v132/words.py" "$WORK/v132/$d-$x.pdf" > "$WORK/v132/$d-$x.words"
    done
    nrun=$((nrun + 1))
    # rows: count R1..R6 per page; a page with exactly one is a lone row
    per=$(awk '$1 ~ /^R[1-6]$/ {n[$2]++} END {for (p in n) printf "%s:%d ", p, n[p]}' "$WORK/v132/rows-$x.words")
    case " $per" in *":1 "*) rows_bad="$rows_bad $x($per)";; esac
    # head: HEADK on the same page as the table header KH1
    hp=$(awk '$1 == "HEADK" {print $2; exit}' "$WORK/v132/head-$x.words")
    tp=$(awk '$1 == "KH1" {print $2; exit}' "$WORK/v132/head-$x.words")
    [ -n "$hp" ] && [ "$hp" = "$tp" ] || head_bad="$head_bad $x(heading p$hp, table p$tp)"
  done
  # with room to spare the headings stay on the page they start on (START's)
  sed "s/VSPACEX/0.30/" "$WORK/v132/head.tex" > "$WORK/v132/head-room.tex"
  if v132_tex head-room; then
    python3 "$WORK/v132/words.py" "$WORK/v132/head-room.pdf" > "$WORK/v132/head-room.words"
    [ "$(awk '$1 == "HEADK" {print $2; exit}' "$WORK/v132/head-room.words")" = \
      "$(awk '$1 == "START" {print $2; exit}' "$WORK/v132/head-room.words")" ] || head_bad="$head_bad 0.30(moved)"
  else head_bad="$head_bad 0.30:build"; fi
  if [ -z "$rows_bad" ]; then pass "a 6-row grid table split at $nrun positions never leaves a row alone on a page"
  else fail "a grid table left a row alone:$rows_bad"; fi
  if [ -z "$head_bad" ]; then pass "headings directly above a grid table move with it ($nrun positions) and stay put when there is room"
  else fail "heading above a grid table:$head_bad"; fi
else fail "row/heading documents did not convert"; tail -5 "$WORK/v132/rows.pandoc.txt" "$WORK/v132/head.pandoc.txt"; fi
echo

echo "== build =="
for engine in lualatex xelatex pdflatex; do
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=preamble.tex --include-in-header=hdr.tex \
       --pdf-engine="$engine" -o "out-$engine.pdf" > "err-$engine.txt" 2>&1
  then pass "$engine builds"
  else fail "$engine builds"; sed -n '1,12p' "err-$engine.txt"; fi
done

[ -f out-lualatex.pdf ] || { echo; echo "No PDF to check."; exit 1; }

echo
echo "== layouts and numbering =="
for opt in "form" "titlepage" "form,secnum"; do
  case "$opt" in
    form)          printf '\\usepackage[orgchem,form]{nulabreport}\n\\input{chemicals}\n' > p-opt.tex ;;
    titlepage)     printf '\\usepackage[orgchem,titlepage]{nulabreport}\n\\input{chemicals}\n\\renewcommand{\\LabCourse}{Organic Chemistry II}\n\\renewcommand{\\LabInstructor}{A. One, B. Two}\n\\renewcommand{\\LabPerformed}{1 January}\n' > p-opt.tex ;;
    form,secnum)   printf '\\usepackage[orgchem,form]{nulabreport}\n\\labsetup{secnumbers=arabic}\n\\input{chemicals}\n' > p-opt.tex ;;
  esac
  if ! have_font "STIX Two Math"; then
    printf '\\labsetup{mathfont=TeX Gyre Termes Math}\n' >> p-opt.tex
  fi
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=p-opt.tex --include-in-header=hdr.tex \
       --pdf-engine=xelatex -o "opt.pdf" > /dev/null 2>&1
  then pass "$opt builds"
  else fail "$opt builds"; fi
done

echo
echo "== v1.5+ features =="
# Everything the original LR_sample.md predates: IR stacks/compare/page,
# chromatograms + stack, the built-in titration plot kind, prelab mode (\procstep,
# \prelabphysical/\prelabhazards), peer-share mode. One lualatex build each
# (not multiplied across engines/layouts/schemes like the matrix above --
# these check that the feature builds and measures right, not cross-engine
# agreement, which the existing matrix already covers elsewhere).
for fixture in plots prelab peer; do
  if pandoc "LR_sample_$fixture.md" --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header="$fixture-preamble.tex" \
       --pdf-engine=lualatex -o "$fixture.pdf" > "$fixture-err.txt" 2>&1
  then pass "$fixture fixture builds"
  else fail "$fixture fixture builds"; sed -n '1,12p' "$fixture-err.txt"; fi
done

# genchem's tableskip/captionskip default (v1.22.0): a tiny probe, not a
# full fixture -- no fixture in this suite exercises genchem at all
# otherwise, and this is a package-internal register value pdftotext can't
# see, so \typeout to the log is the only way to check it.
cat > genchem-probe.tex << 'TEXEOF'
\documentclass{article}
\usepackage[genchem]{nulabreport}
\makeatletter
\typeout{PROBE-TABLESKIP=\the\LabTableSkip}
\typeout{PROBE-CAPTIONSKIP=\the\LabCaptionSkip}
\makeatother
\begin{document}x\end{document}
TEXEOF
if lualatex -interaction=nonstopmode -halt-on-error genchem-probe.tex \
     > genchem-probe.txt 2>&1
then
  got_t=$(grep -o 'PROBE-TABLESKIP=[0-9.]*pt' genchem-probe.txt | head -1)
  got_c=$(grep -o 'PROBE-CAPTIONSKIP=[0-9.]*pt' genchem-probe.txt | head -1)
  if [ "$got_t" = "PROBE-TABLESKIP=1.0pt" ] && [ "$got_c" = "PROBE-CAPTIONSKIP=1.0pt" ]
  then pass "genchem defaults tableskip/captionskip to 1pt ($got_t, $got_c)"
  else fail "genchem tableskip/captionskip default wrong (got $got_t, $got_c, want 1.0pt each)"
  fi
else fail "genchem default probe failed to build"; sed -n '1,12p' genchem-probe.txt
fi

# The built-in uvvis kind (v1.31.0), and the claim its range rests on: xmin=/xmax=
# choose the window AND the y axis fits what is left in view. The scan is synthetic:
# A = 40 below 300 nm (a saturated deep-UV end), 0.4 above. Without a window the y
# axis must reach 40; with xmin=350 (alone, or with xmax) it must not (the tick labels
# are read back). One-sided windows crashed once (pgfmath overflow on an open bound).
python3 - << 'PYEOF'
with open("uvvis-probe.csv", "w") as f:
    f.write("wavelength,absorbance\n")
    for w in range(200, 701, 5):
        f.write(f"{w},{40.0 if w < 300 else 0.4}\n")
PYEOF
for v in full:"" win:",xmin=350,xmax=700" lo:",xmin=350"; do
  tag=${v%%:*}; opt=${v#*:}
  printf '\\documentclass{article}\\usepackage[qca]{nulabreport}\\labsetup{furniture=false}\\pagestyle{empty}\\begin{document}\\labplot[kind=uvvis%s][none]{uvvis-probe.csv}{}{}\\end{document}\n' "$opt" > "uvvis-$tag.tex"
  if lualatex -interaction=nonstopmode -halt-on-error "uvvis-$tag.tex" > "uvvis-$tag.txt" 2>&1
  then pdftotext -layout "uvvis-$tag.pdf" "uvvis-$tag.out"
  else fail "uvvis probe ($tag) failed to build"; sed -n '1,12p' "uvvis-$tag.txt"; : > "uvvis-$tag.out"
  fi
done
if grep -q 'Wavelength / nm' uvvis-full.out && grep -q 'Absorbance' uvvis-full.out \
   && grep -qE '(^|[[:space:]])40([[:space:]]|$)' uvvis-full.out \
   && ! grep -qE '(^|[[:space:]])40([[:space:]]|$)' uvvis-win.out \
   && ! grep -qE '(^|[[:space:]])40([[:space:]]|$)' uvvis-lo.out \
   && grep -q '0.4' uvvis-win.out
then pass "uvvis kind: labels, and xmin/xmax (or xmin alone) refit the y axis to the window (no 40 on the tick labels with xmin=350)"
else fail "uvvis kind: window did not refit the y axis (or labels missing)"; sed -n '1,30p' uvvis-win.out; sed -n '1,30p' uvvis-lo.out
fi

# Heading style toggle and font keys (v1.23.0). Tiny documents, lualatex,
# judged by what pdftotext reads back: house headings are upper-cased with a
# Roman numeral and a colon on level 2; headings=latex is ordinary
# "1  Introduction" / "1.1  Theory". The option and the \labsetup key must
# agree, and an uninstalled font must be a warning, not a fatal error.
for variant in house latex-option latex-key font-missing; do
  case "$variant" in
    house)        opts="orgchem"; extra="" ;;
    latex-option) opts="orgchem,latexheadings"; extra="" ;;
    latex-key)    opts="orgchem"; extra='\labsetup{headings=latex}' ;;
    font-missing) opts="orgchem"; extra='\labsetup{mainfont={NoSuchFontXYZ},monofont={NoSuchMonoXYZ}}' ;;
  esac
  cat > "hd-$variant.tex" << TEXEOF
\documentclass{article}
\usepackage{fontspec}
\usepackage[$opts]{nulabreport}
$extra
\begin{document}
\section{Introduction}
Body text.
\subsection{Theory}
More text.
\end{document}
TEXEOF
  if lualatex -interaction=nonstopmode -halt-on-error "hd-$variant.tex" \
       > "hd-$variant.txt" 2>&1
  then
    t=$(pdftotext "hd-$variant.pdf" - 2>/dev/null | tr '\n' ' ')
    case "$variant" in
      house)
        case "$t" in *"INTRODUCTION"*"Theory:"*) pass "house headings: I. INTRODUCTION / Theory:" ;;
                     *) fail "house headings wrong: $t" ;; esac ;;
      latex-option|latex-key)
        case "$t" in *"1"*"Introduction"*"1.1"*"Theory"*)
                       case "$t" in *INTRODUCTION*|*"Theory:"*) fail "$variant: house heading traits leaked: $t" ;;
                                    *) pass "$variant gives ordinary LaTeX headings" ;; esac ;;
                     *) fail "$variant headings wrong: $t" ;; esac ;;
      font-missing)
        if grep -q "not found" "hd-$variant.txt"
        then pass "an uninstalled font is a warning, not an error"
        else fail "missing-font warning not emitted"; fi ;;
    esac
  else fail "heading probe $variant failed to build"; sed -n '1,12p' "hd-$variant.txt"; fi
done

# Date normalisation (v1.26.4). \Lab@dateprint is fed the front-matter spellings
# found in real reports; the long and numeric forms are read back with pdftotext.
# Then the plain form: `performed:` beats `date:`, a date too long for the field
# wraps at a word (never inside d.m.y), datenorm=false prints what was typed.
cat > dates.tex << 'TEXEOF'
\documentclass{article}
\usepackage[british]{babel}
\usepackage[qca]{nulabreport}
\makeatletter
\newcommand{\T}[2]{\gdef\x{#2}\par\noindent[#1] \Lab@dateprint{long}{\x} / \Lab@dateprint{num}{\x}}
\begin{document}
\T{a}{15.09.2026 and 22.09.2026}
\T{b}{17 September 2026}
\T{c}{20 and 27 August, and 3 and 10 September 2026}
\T{d}{30.12.2026 and 05.01.2027}
\T{e}{17-24.09.2026}
\T{f}{September 17, 2026}
\T{g}{Fall 2026}
\T{h}{17/09/2026}
\T{i}{\today}
\T{j}{15th and 22nd September 2026}
\end{document}
TEXEOF
if lualatex -interaction=nonstopmode -halt-on-error dates.tex > dates.txt 2>&1; then
  d=$(pdftotext dates.pdf - | tr '\n' ' ')
  today_long=$(python3 -c "import datetime as D;n=D.date.today();s='th' if 10<n.day<14 else {1:'st',2:'nd',3:'rd'}.get(n.day%10,'th');print(f'{n.day}{s} {n:%B %Y}')")
  today_num=$(date +%d.%m.%Y)
  ok=1
  for want in "[a] 15th and 22nd September 2026 / 15 and 22.09.2026" \
              "[b] 17th September 2026 / 17.09.2026" \
              "[c] 20th and 27th August, and 3rd and 10th September 2026 / 20 and 27.08, and 03 and 10.09.2026" \
              "[d] 30th December 2026 and 5th January 2027 / 30.12.2026 and 05.01.2027" \
              "[e] 17th–24th September 2026 / 17–24.09.2026" \
              "[f] 17th September 2026 / 17.09.2026" \
              "[g] Fall 2026 / Fall 2026" \
              "[h] 17/09/2026 / 17/09/2026" \
              "[i] $today_long / $today_num" \
              "[j] 15th and 22nd September 2026 / 15 and 22.09.2026"; do
    case "$d" in *"$want"*) ;; *) ok=0; fail "date conversion: expected '$want'"; ;; esac
  done
  [ $ok -eq 1 ] && pass "dates: every recognised spelling converts, non-dates and D/M/Y pass through untouched"
else fail "date probe failed to build"; sed -n '1,12p' dates.txt; fi

for variant in both dateonly wrap group off; do
  case "$variant" in
    both)     fm='\date{24.09.2026}\renewcommand{\LabPerformed}{17 September 2026}'; opt="" ;;
    dateonly) fm='\date{17 September 2026}'; opt="" ;;
    wrap)     fm='\date{24.09.2026}\renewcommand{\LabPerformed}{15.09.2026 and 22.09.2026}'; opt="" ;;
    group)    fm='\date{24.09.2026}\renewcommand{\LabPerformed}{15.09.2026 and 22.09.2026}\renewcommand{\LabGroup}{B3}'; opt="" ;;
    off)      fm='\date{17 September 2026}'; opt='\labsetup{datenorm=false}' ;;
  esac
  cat > "df-$variant.tex" << TEXEOF
\documentclass{article}
\usepackage[qca]{nulabreport}
$opt
\author{A. Student}\title{T}$fm
\begin{document}\maketitle Body.\end{document}
TEXEOF
  if lualatex -interaction=nonstopmode -halt-on-error "df-$variant.tex" > "df-$variant.txt" 2>&1; then
    t=$(pdftotext -layout "df-$variant.pdf" - | tr '\n' ' ')
    case "$variant" in
      both)     case "$t" in *"17.09.2026"*) case "$t" in *"24.09.2026"*) fail "form shows date: although performed: is set" ;; *) pass "plain form: performed: wins over date:" ;; esac ;; *) fail "form lacks performed date: $t" ;; esac ;;
      dateonly) case "$t" in *"17.09.2026"*) pass "plain form: date: used when performed: is absent, converted to d.m.y" ;; *) fail "form date not converted: $t" ;; esac ;;
      wrap)     case "$t" in *"15 and"*"22.09.2026"*) pass "plain form: a long date wraps at a word, d.m.y stays whole" ;; *) fail "form wrap wrong: $t" ;; esac ;;
      group)    if grep -q "Date field wraps\|date field wraps" "df-$variant.txt"; then pass "plain form: wrapped date with a Group set warns"; else fail "no warning for wrapped date with Group"; fi ;;
      off)      case "$t" in *"17 September 2026"*) pass "datenorm=false prints the date as typed" ;; *) fail "datenorm=false still converted: $t" ;; esac ;;
    esac
  else fail "date form probe $variant failed to build"; sed -n '1,12p' "df-$variant.txt"; fi
done

# MS and NMR plot kinds (v1.28.0, labels v1.28.1). Two sticks, and three lines
# plus a solvent line drawn with every form of the `fan` label: a straight
# label over its line, two fanned on bent leaders, and a callout (empty knee)
# for the solvent. pdftotext must read every label, and the reversed delta
# axis must read high to low, left to right.
cat > spec.tex << 'TEXEOF'
\begin{filecontents*}[overwrite]{spec-ms.csv}
mz,intensity
77,60
105,100
\end{filecontents*}
\begin{filecontents*}[overwrite]{spec-nmr.csv}
shift,intensity
200,0
150.2,0
150,40
149.8,0
129.3,0
129.1,100
128.9,0
128.5,0
128.3,90
128.1,0
77.4,0
77.2,30
77.0,0
0,0
\end{filecontents*}
\documentclass{article}
\usepackage[orgchem]{nulabreport}
\labsetup{furniture=false}
\begin{document}
\labplot[kind=ms]{spec-ms.csv}{77/60/64/,105/100/104/}{MS probe.}
\labplot[kind=nmr, ymax=120]{spec-nmr.csv}
  {150.0/40/44/150.00/44/,129.1/100/102/132.00/106/,128.3/90/102/125.00/106/,77.2/30//60.00/38/solvent}
  {NMR probe.}
\end{document}
TEXEOF
if lualatex -interaction=nonstopmode -halt-on-error spec.tex > spec.txt 2>&1; then
  t=$(pdftotext -layout spec.pdf - | tr '\n' ' ')
  ok=1
  for want in 77 105 150.0 129.1 128.3 solvent; do
    case "$t" in *"$want"*) ;; *) ok=0; fail "ms/nmr kinds: label '$want' not in the PDF" ;; esac
  done
  [ $ok -eq 1 ] && pass "ms/nmr kinds build; sticks, fanned, straight and callout labels all print"
  if pdftotext -layout spec.pdf - | grep -Eq '^ *200( +[0-9]+)+ +0 *$'
  then pass "nmr kind: delta axis runs high to low, left to right"
  else fail "nmr kind: delta axis not reversed ($(pdftotext -layout spec.pdf - | grep -E '(^| )200( |$)' | head -1 | tr -s ' '))"
  fi
else fail "ms/nmr kinds probe failed to build"; grep -A3 '^!' spec.txt | head -12; fi

# irspec spectrum on three of the spectra demo's synthetic figures (drawn by its
# make-images.py): calibration, the m/z labels printed on the MS figure, the shifts the
# 13C one was drawn with
# (exit 0 = every check passed; the arguments are examples/tex/spectra-demo/make.sh's)
if [ ${#IRSPEC[@]} -eq 0 ]; then
  echo "  skip spectrum digitising (needs irspec)"
else
need_py spectrum_digitize PIL numpy
if python3 "$HERE/tests/test_spectrum_digitize.py" > "$WORK/sd-regressions.txt" 2>&1
then pass "spectrum_digitize synthetic regressions"
else fail "spectrum_digitize synthetic regressions"; cat "$WORK/sd-regressions.txt"; fi
SDI="$HERE/examples/tex/spectra-demo/img"
if "${IRSPEC[@]}" spectrum ms "$SDI/synthetic_ms_ester.png" --x-ticks 51:1 --y-ticks 0:20 \
     --check 51,63,77,91,103,131,162 --labels 51,63,77,91,103,131,162 --out sd-ms.csv > sd-ms.txt 2>&1
then pass "spectrum_digitize ms: the MS figure calibrates, its 7 printed m/z found"
else fail "spectrum_digitize ms on the MS figure (exit $?)"; tail -5 sd-ms.txt; fi
if "${IRSPEC[@]}" spectrum nmr "$SDI/synthetic_13c_ester.png" --x-ticks 200:-20 --solvent 77.16 \
     --check "167.5,145.0,134.6,130.6,129.1,128.3,117.9,51.9" --out sd-nmr.csv --list-out sd-nmr.list > sd-nmr.txt 2>&1 \
   && grep -q '/solvent$' sd-nmr.list
then pass "spectrum_digitize nmr: the 13C figure's 8 lines within 3 px of the drawn shifts, solvent marked"
else fail "spectrum_digitize nmr on the 13C figure"; tail -5 sd-nmr.txt; fi
# 1H and a printed figure's layout (v1.28.2): the five integrals as H against what
# the picture was drawn with (1, 2, 3, 1, 3), and the \labplot call it
# writes (--tex-out, insets inside the plot via inset=) must build and print
# both insets' tick labels.
if "${IRSPEC[@]}" spectrum nmr "$SDI/synthetic_1h_ester.png" --x-ticks 10:-1 \
     --inset 7.8:-0.1 --inset 6.5:-0.1 --solvent 7.26 --decimals 2 --mhz 500 --protons 10 \
     --out sd-h1.csv --multiplets-out sd-h1-mult.csv --tex-out sd-h1.tex > sd-h1.txt 2>&1
then
  got=$(python3 -c 'import csv,sys; print(" ".join(r["integral"] for r in csv.DictReader(open(sys.argv[1]))))' sd-h1-mult.csv)
  if [ "$got" = "1.00 2.00 3.00 1.00 3.00" ]
  then pass "spectrum_digitize 1H: the integrals $got H (drawn with 1 2 3 1 3)"
  else fail "spectrum_digitize 1H: the integrals read '$got'"; fi
  printf '\\documentclass{article}\\usepackage[orgchem]{nulabreport}\\labsetup{furniture=false}\\begin{document}\\input{sd-h1.tex}\\end{document}\n' > sd-h1-doc.tex
  if lualatex -interaction=nonstopmode -halt-on-error sd-h1-doc.tex > sd-h1-doc.txt 2>&1; then
    t=$(pdftotext -layout sd-h1-doc.pdf - | tr '\n' ' ')
    case "$t" in *"7.8"*"7.3"*"6.5"*"6.4"*|*"6.5"*"6.4"*"7.8"*"7.3"*) pass "--tex-out call builds; both insets drawn inside the plot (their tick labels print)" ;;
                 *) fail "--tex-out call: inset tick labels missing: $t" ;; esac
  else fail "--tex-out call (inset=) failed to build"; grep -A3 '^!' sd-h1-doc.txt | head -8; fi
  # v1.28.4: its five integral curves are written (four nan rows between
  # them), the call carries integrals=, and they are drawn: the same call
  # without the key renders with less black ink (the trace is nuirred)
  ncurve=$(python3 -c 'import sys; r=open(sys.argv[1]).read().splitlines(); print(sum(l=="nan,nan" for l in r)+1 if len(r)>1 else 0)' sd-h1_integrals.csv 2>/dev/null)
  if [ "$ncurve" = "5" ] && grep -q 'integrals=sd-h1_integrals.csv' sd-h1.tex; then
    grep -v 'integrals=' sd-h1.tex > sd-h1-noint.tex
    sed 's/sd-h1.tex/sd-h1-noint.tex/' sd-h1-doc.tex > sd-h1-noint-doc.tex
    if lualatex -interaction=nonstopmode -halt-on-error sd-h1-noint-doc.tex > sd-h1-noint-doc.txt 2>&1 \
       && pdftoppm -r 100 -png -f 1 -l 1 sd-h1-doc.pdf sd-h1-int && pdftoppm -r 100 -png -f 1 -l 1 sd-h1-noint-doc.pdf sd-h1-noint \
       && python3 - sd-h1-int-1.png sd-h1-noint-1.png <<'PY'
import sys, numpy as np
from PIL import Image
# grey or black pixels (a 0.5 pt stroke at 100 dpi is mostly light grey);
# the synthetic 1H figure: clearly more black ink with the curves than without
k = [int((np.abs(np.diff(a.astype(int), axis=2)).max(2) < 30).__and__(a.max(2) < 230).sum())
     for a in (np.array(Image.open(f).convert("RGB")) for f in sys.argv[1:3])]
sys.exit(0 if k[0] > k[1] + 500 else 1)
PY
    then pass "1H integral curves: the five written (integrals=) and drawn in black over the trace"
    else fail "1H integral curves: integrals= drew no extra black ink"; fi
  else fail "1H integral curves: expected 5 curves and integrals= in --tex-out (got '$ncurve')"; fi
else fail "spectrum_digitize 1H on the 1H figure (exit $?)"; tail -5 sd-h1.txt; fi
# An integral the finders do not pair is taken out of the trace (v1.28.3:
# Figs. 15.3 and 21.9 drew one as a solid bar), and nothing of the spectrum
# goes with it: a synthetic trace with a line, its broken-off tip, a rising
# integral piece over the baseline, and a broad line an integral passes under.
if python3 - <<'PY' > sd-float.txt 2>&1
import sys, numpy as np
from irspec import spectrum_digitize as sd
m = np.zeros((200, 300), bool)
m[180:183, :] = True
m[60:183, 50:53] = True
m[40:52, 51:53] = True
for c in range(120, 200):
    m[120 - (c - 120) // 4:123 - (c - 120) // 4, c] = True
x = np.arange(220, 290)
top = (180 - 90 * np.exp(-((x - 255) / 12.0) ** 2)).astype(int)
m[180:183, 220:290] = False
for c, t in zip(x, top):
    m[t:t + 3, c] = True
for c in range(222, 288):
    r = 170 - (c - 222) // 8
    if abs(r - top[c - 220]) > 6:
        m[r:r + 3, c] = True
out, n = sd.drop_floating(m, 3)
sys.exit(0 if (not out[100:130, 120:200].any() and out[40:52, 51:53].all() and out[60:183, 50:53].all()
               and all(out[t, c] for c, t in zip(x, top) if abs(c - 255) < 8)) else 1)
PY
then pass "spectrum_digitize: a floating integral piece leaves the trace; a line, its broken tip and a broad line stay"
else fail "spectrum_digitize drop_floating"; tail -5 sd-float.txt; fi
fi
# inset= on a stack is ignored, with a warning
printf '\\documentclass{article}\\usepackage[orgchem]{nulabreport}\\labsetup{furniture=false}\\begin{document}\\labstack[kind=nmr, inset={csv=spec-nmr.csv, box={1,2,3,4}}]{\\labpanel{spec-nmr.csv}{}{}}{S.}\\end{document}\n' > sd-stack.tex
if lualatex -interaction=nonstopmode sd-stack.tex > sd-stack.txt 2>&1 && grep -q "inset= is for" sd-stack.log
then pass "inset= on a \\labstack warns and is ignored"
else fail "inset= on a \\labstack: no warning"; fi
# and integrals= (v1.28.4)
printf '\\documentclass{article}\\usepackage[orgchem]{nulabreport}\\labsetup{furniture=false}\\begin{document}\\labstack[kind=nmr, integrals=spec-nmr.csv]{\\labpanel{spec-nmr.csv}{}{}}{S.}\\end{document}\n' > sd-stack2.tex
if lualatex -interaction=nonstopmode sd-stack2.tex > sd-stack2.txt 2>&1 && grep -q "integrals= is for" sd-stack2.log
then pass "integrals= on a \\labstack warns and is ignored"
else fail "integrals= on a \\labstack: no warning"; fi
# xsize/ysize (v1.28.4): the same picture as pgfplots' x/y post scale, and a
# smaller one than the default (ink box measured at 100 dpi)
for v in "def:" "xs:, xsize=0.6, ysize=0.4" "ps:, x post scale=0.6, y post scale=0.4"; do
  printf '\\documentclass{article}\\usepackage[orgchem]{nulabreport}\\labsetup{furniture=false}\\pagestyle{empty}\\begin{document}\\labplot[kind=ms%s][none]{spec-ms.csv}{}{}\\end{document}\n' "${v#*:}" > "size-${v%%:*}.tex"
  lualatex -interaction=nonstopmode -halt-on-error "size-${v%%:*}.tex" > "size-${v%%:*}.txt" 2>&1 \
    && pdftoppm -r 100 -png -f 1 -l 1 "size-${v%%:*}.pdf" "size-${v%%:*}"
done
if python3 - size-def-1.png size-xs-1.png size-ps-1.png <<'PY'
import sys, numpy as np
from PIL import Image
a = [np.array(Image.open(f).convert("L")) < 200 for f in sys.argv[1:4]]
def box(m):
    r, c = np.nonzero(m); return c.max() - c.min(), r.max() - r.min()
(w0, h0), (w1, h1) = box(a[0]), box(a[1])
sys.exit(0 if (a[1] == a[2]).all() and 0.5 < w1 / w0 < 0.75 and 0.35 < h1 / h0 < 0.65 else 1)
PY
then pass "xsize/ysize: the same picture as x/y post scale, 60 % x 40 % of the default plot"
else fail "xsize/ysize do not resize as x/y post scale"; fi

# A report whose LAST block is `# References` (v1.26.3). citeproc, which runs
# ahead of the Lua filter, marks a trailing heading `unnumbered`, so the heading
# printed as "REFERENCES" on the first build and "II. REFERENCES" once anything
# followed it. Same text with and without a trailing comment must give the same
# numbered heading, in the LaTeX pandoc hands the engine and in the built PDF.
printf -- '---\ntitle: Trailing references\n---\n\n# Introduction\n\nText [@pubchem].\n\n# References\n' > refs-last.md
{ cat refs-last.md; printf '\n<!-- trailing comment -->\n'; } > refs-last-c.md
for v in refs-last refs-last-c; do
  pandoc "$v.md" --citeproc --lua-filter=nulabreport.lua --metadata-file=metadata.yaml \
    -t latex -o "$v.tex" 2> "$v.txt"
  if grep -q '^\\section{References}' "$v.tex"
  then pass "$v: References heading is a numbered section"
  else fail "$v: References heading lost its number ($(grep -m1 'References}' "$v.tex"))"
  fi
done
if pandoc refs-last.md --citeproc --lua-filter=nulabreport.lua --metadata-file=metadata.yaml \
     --include-in-header=preamble.tex --include-in-header=hdr.tex \
     --pdf-engine=lualatex -o refs-last.pdf > refs-last-build.txt 2>&1
then
  if pdftotext refs-last.pdf - 2>/dev/null | tr '\n' ' ' | grep -Eq 'II\. +REFERENCES'
  then pass "trailing # References prints \"II. REFERENCES\""
  else fail "trailing # References is not numbered in the PDF"; fi
else fail "trailing-References fixture failed to build"; sed -n '1,12p' refs-last-build.txt; fi

echo
echo "== short tables kept whole, and the limit (v1.28.16) =="
# A 4-row booktabs table is kept whole by default: every row but the last ends `\\*`. The limit is `tablekeep:` (document),
# `{.keep}` / `{.nokeep}` / `{keep=N}` (one table), and pdfmd's --table-keep. Read off the LaTeX the filter writes, so it
# does not depend on where a page happens to break; the page-level effect was measured by hand when this was added.
keep_doc() {  # keep_doc FILE FRONT-MATTER-EXTRA CAPTION-ATTRS
  printf -- '---\ntitle: T\n%b---\n\n| Run | Mass |\n|---|---:|\n| 1 | 1.01 |\n| 2 | 1.02 |\n| 3 | 1.03 |\n| 4 | 1.04 |\n\nTable: Four rows. %s\n' "$2" "$3" > "$1"
}
keep_stars() { pandoc "$1" -t latex --lua-filter=nulabreport.lua 2>/dev/null | grep -c '\\\\\*$'; }
keep_doc k-default.md "" ""
keep_doc k-nokeep.md "" "{.nokeep}"
keep_doc k-keep.md "tablekeep: 0\n" "{.keep}"
keep_doc k-keep4.md "tablekeep: 2\n" "{keep=4}"
keep_doc k-doc0.md "tablekeep: 0\n" ""
keep_doc k-doc2.md "tablekeep: 2\n" ""
for spec in "k-default.md 3" "k-nokeep.md 0" "k-keep.md 3" "k-keep4.md 3" "k-doc0.md 0" "k-doc2.md 0"; do
  # shellcheck disable=SC2086  # Split the fixed pair into two arguments.
  set -- $spec
  got="$(keep_stars "$1")"
  if [ "$got" = "$2" ]; then pass "$1: $got rows end with the no-break \\\\*"
  else fail "$1: $got rows end with \\\\*, want $2"; fi
done
if grep -q -- "--table-keep" <<< "$PDFMD_HELP"; then
  keep_doc k-pdfmd.md "" ""
  for spec in "0 0" "10 3"; do
    # shellcheck disable=SC2086  # Split the fixed pair into two arguments.
    set -- $spec
    if "${SPDFMD[@]}" "${NOCACHE[@]}" --no-stamp --no-backup k-pdfmd.md --to latex --table-keep "$1" -o k-pdfmd.tex >/dev/null 2>&1 \
       && [ "$(grep -c '\\\\\*$' k-pdfmd.tex)" = "$2" ]
    then pass "pdfmd --table-keep $1: $2 rows end with \\\\*"
    else fail "pdfmd --table-keep $1 did not give $2 rows ending with \\\\*"; fi
  done
else
  echo "  skip pdfmd --table-keep (this pdfmd is older than 3.30.2)"
fi

echo
echo "== tables inside multicols (v1.29.1, tablestyle v1.29.2) =="
# A longtable cannot sit inside multicols ("longtable not in 1-column mode"), so a table between a raw
# \begin{multicols} and \end{multicols} is written through \LabMulticolTable (v2.2.2: it fits the column, or
# splits across columns and pages, and carries \captionof); one after it stays a labtabularbt (longtable).
# Read off the LaTeX the filter writes, then one real build.
# shellcheck disable=SC2016  # The backticks are Markdown fences.
printf -- '---\ntitle: T\n---\n\n```{=latex}\n\\begin{multicols}{2}\n```\n\n| Run | Mass |\n|---|---:|\n| 1 | 1.01 |\n\nTable: Inside. {#tbl:mc}\n\n```{=latex}\n\\end{multicols}\n```\n\n| Run | Mass |\n|---|---:|\n| 1 | 1.01 |\n\nTable: Outside. {#tbl:out}\n' > mcol.md
pandoc mcol.md -t latex --lua-filter=nulabreport.lua -o mcol.tex 2> mcol.txt
if [ "$(grep -c '^\\LabMulticolTable{' mcol.tex)" = 1 ] && [ "$(grep -c '^\\begin{labtabularbt}' mcol.tex)" = 1 ] \
   && grep -q '\\captionof{table}{Inside.\\label{tbl:mc}}' mcol.tex
then pass "a table inside multicols goes through \\LabMulticolTable with \\captionof; one after it is still a labtabularbt"
else fail "tables in multicols: wrong LaTeX ($(grep -c '^\\LabMulticolTable{' mcol.tex) LabMulticolTable, $(grep -c 'begin{labtabularbt}' mcol.tex) labtabularbt)"; fi
pandoc mcol.md -t latex -M tablestyle=grid --lua-filter=nulabreport.lua -o mcol-grid.tex 2> mcol-grid.txt
if grep -q '^\\LabMulticolTable{|' mcol-grid.tex && grep -q '\\captionof{table}{Inside.\\label{tbl:mc}}' mcol-grid.tex \
   && ! grep -q 'toprule' mcol-grid.tex && grep -A9 '^\\LabMulticolTable{|' mcol-grid.tex | grep -q 'hline'
then pass "under tablestyle: grid a table inside multicols has full rules and the caption below"
else fail "tables in multicols under tablestyle: grid: wrong LaTeX"; fi
if pandoc mcol.md --lua-filter=nulabreport.lua --metadata-file=metadata.yaml \
     --include-in-header=preamble.tex --include-in-header=hdr.tex \
     --pdf-engine=lualatex -o mcol.pdf > mcol-build.txt 2>&1
then pass "a report with a table inside multicols builds"
else fail "a report with a table inside multicols does not build"; sed -n '1,12p' mcol-build.txt; fi

echo
echo "== house-style regressions =="
if python3 "$HERE/tests/test_style_regressions.py" > "$WORK/style-regressions.txt" 2>&1
then pass "house-style LaTeX regressions"
else fail "house-style LaTeX regressions"; cat "$WORK/style-regressions.txt"; fi

echo
echo "== irspec gc regressions =="
if [ ${#IRSPEC[@]} -eq 0 ]; then
  echo "  skip (needs irspec)"
else
need_py gc_tool numpy
if python3 "$HERE/tests/test_gc_tool.py" > "$WORK/gc-regressions.txt" 2>&1
then pass "gc_tool synthetic measurements"
else fail "gc_tool synthetic measurements"; cat "$WORK/gc-regressions.txt"; fi

fi
echo
echo "== pack.py archives =="
if python3 "$HERE/tests/test_pack.py" > "$WORK/pack-regressions.txt" 2>&1
then pass "pack.py materialised archives, preserved links and extracted split-report build"
else fail "pack.py archive regressions"; cat "$WORK/pack-regressions.txt"; fi

echo
echo "== update.py (v1.23.0) =="
if python3 "$HERE/tests/test_update.py" > "$WORK/update-regressions.txt" 2>&1
then pass "update.py library merge regressions"
else fail "update.py library merge regressions"; cat "$WORK/update-regressions.txt"; fi
# A classmate's own library must survive an update: one of her compounds is
# not in the package, one package compound is missing from hers, and one she
# edited differs. After `sync --apply`: her extra compound is still there, her
# edited value is still hers, every package compound is present, the missing
# one was added, the previous file was backed up, and a second run is a no-op.
UPD="$WORK/upd"; mkdir -p "$UPD"
python3 - "$HERE" "$UPD" << 'PYEOF'
import re, sys
from pathlib import Path
here, upd = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(here / "scripts"))
import update as u
t = (here / "package/library/chemicals.tex").read_text()
es = u.parse(t, "chem")
mine = t[:es[0].start] + "\n\n".join(e.text for e in es[1:6]) + \
    "\n\n\\DeclareChemical{peer-only}{\n  name = Peer only,\n  mm = 1.00,\n}\n"
# hers has its own value for the 2nd compound
mine = re.sub(r"(mm\s*=\s*)[0-9.]+", r"\g<1>999.99", mine, count=1)
(upd / "chemicals.tex").write_text(mine)
(upd / "n.txt").write_text(f"{len(es)}\n{es[0].key}\n")
PYEOF
if python3 "$HERE/scripts/update.py" sync "$UPD" --apply --brief > "$UPD/out.txt" 2>&1
then
  # shellcheck disable=SC2015  # Report failure if the check or its output fails.
  python3 - "$HERE" "$UPD" << 'PYEOF' && pass "sync merges the release into a private library without losing anything" || fail "sync lost or mangled the private library (see $UPD/out.txt)"
import re, sys
from pathlib import Path
here, upd = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(here / "scripts"))
import update as u
total, first = (upd / "n.txt").read_text().split()
after = {e.key for e in u.parse((upd / "chemicals.tex").read_text(), "chem")}
pkg = {e.key for e in u.parse((here / "package/library/chemicals.tex").read_text(), "chem")}
assert "peer-only" in after, "her own compound was lost"
assert pkg <= after, "a package compound is missing after sync"
assert "999.99" in (upd / "chemicals.tex").read_text(), "her edit was overwritten"
assert list((upd / "nulab-backups").glob("chemicals.tex.*")), "no backup made"
PYEOF
  # shellcheck disable=SC2015  # Report failure if the check or its output fails.
  python3 "$HERE/scripts/update.py" sync "$UPD" --brief 2>&1 | grep -q "new in release: 0" \
    && pass "a second sync finds nothing new (idempotent)" \
    || fail "second sync still wants to add entries"
else fail "update.py sync failed"; sed -n '1,12p' "$UPD/out.txt"; fi

echo
echo "== markdown / plain-LaTeX parity (v1.24.0) =="
# The same body typeset (a) by pandoc's template + the shipped metadata.yaml and
# (b) under a plain \documentclass + \usepackage{nulabreport} must come out
# identical, line for line. This is what the "standalone defaults" block in
# nulabreport.sty exists for (microtype, emergencystretch, British babel,
# fontspec defaults, house fonts). Needs the real house fonts: the sandbox
# substitutes them, so it is skipped there rather than failing on a font that
# was never going to match.
if have_font "STIX Two Text" && have_font "JetBrains Mono"; then
  cat > parity.md << 'MDEOF'
---
title: Parity check
author: A. Student
date: "01.01.2026"
---

# Introduction

Ordinary justified paragraph text long enough to wrap over several lines, with
$E = mc^2$ inline, a range 1--2 and a dash --- so that ligatures, hyphenation and
line breaking are all exercised by the comparison in the same way twice over.

## Theory

| Quantity | Value |
|:--|--:|
| Mass, g | 0.123 |
| Yield, % | 45.6 |

: Masses and yield

# Discussion

$$K = \frac{[A]}{[B]}$$

A closing paragraph, again long enough to need at least two lines on the page,
so that the last line of the text block is compared as well.
MDEOF
  printf '\\usepackage[orgchem]{nulabreport}\n\\input{chemicals}\n' > parity-pre.tex
  printf '\\renewcommand{\\LabExperiment}{1}\n' > parity-hdr.tex
  if pandoc parity.md --lua-filter=nulabreport.lua --metadata-file="$META/metadata.yaml" \
       --include-in-header=parity-pre.tex --include-in-header=parity-hdr.tex \
       --pdf-engine=lualatex -o parity-md.pdf > parity-err.txt 2>&1 \
     && pandoc parity.md --lua-filter=nulabreport.lua --metadata-file="$META/metadata.yaml" \
       --include-in-header=parity-pre.tex --include-in-header=parity-hdr.tex \
       --standalone -o parity-full.tex >> parity-err.txt 2>&1
  then
    python3 - << 'PYEOF'
s = open("parity-full.tex").read()
body = s[s.index("\\title{"):]
open("parity-tex.tex", "w").write(
    "\\documentclass[12pt,a4paper]{article}\n"
    "\\usepackage[top=1in,bottom=1.17in,left=1in,right=1in]{geometry}\n"
    "\\usepackage[orgchem]{nulabreport}\n\\input{chemicals}\n"
    "\\renewcommand{\\LabExperiment}{1}\n" + body)
PYEOF
    lualatex -interaction=nonstopmode parity-tex.tex > parity-tex1.txt 2>&1
    lualatex -interaction=nonstopmode parity-tex.tex > parity-tex2.txt 2>&1
    if [ -f parity-tex.pdf ] \
       && [ "$(pdfinfo parity-md.pdf | grep Pages)" = "$(pdfinfo parity-tex.pdf | grep Pages)" ] \
       && [ "$(pdftotext -layout parity-md.pdf - | sed 's/[[:space:]]*$//')" = "$(pdftotext -layout parity-tex.pdf - | sed 's/[[:space:]]*$//')" ]
    then pass "a plain-LaTeX document is line-for-line identical to the markdown build"
    else fail "markdown and plain-LaTeX builds of the same body differ (parity-md.pdf vs parity-tex.pdf)"
    fi
  else fail "parity fixture did not build"; sed -n '1,12p' parity-err.txt; fi
else
  echo "  skip  parity check needs STIX Two Text and JetBrains Mono installed"
fi

echo
echo "== colour schemes =="
for scheme in black gold word; do
  cp preamble.tex p-scheme.tex
  printf '\\labsetup{scheme=%s}\n' "$scheme" >> p-scheme.tex
  if pandoc LR_sample.md --citeproc --lua-filter=nulabreport.lua \
       --metadata-file=metadata.yaml \
       --include-in-header=p-scheme.tex --include-in-header=hdr.tex \
       --pdf-engine=lualatex -o "sch-$scheme.pdf" > /dev/null 2>&1
  then pass "scheme=$scheme builds"
  else fail "scheme=$scheme builds"; fi
done

echo
echo "== check =="
need_py check pypdf PIL numpy
python3 - <<'PY'
import re, sys, warnings, subprocess
warnings.filterwarnings("ignore")
import pypdf
from PIL import Image
import numpy as np

bad = []
def pass_(m): print(f"  ok   {m}")
def fail_(m): print(f"  FAIL {m}"); bad.append(m)

r = pypdf.PdfReader("out-lualatex.pdf")
shapes = ["L" if p.mediabox.width > p.mediabox.height else "P" for p in r.pages]

# A true landscape page: physically wider, and NO /Rotate — pdflscape would
# instead leave a portrait box with /Rotate 90 and turn the logo sideways.
if "L" in shapes: pass_(f"landscape page present ({''.join(shapes)})")
else: fail_(f"no landscape page ({''.join(shapes)})")
if all(p.get("/Rotate") in (None, 0) for p in r.pages):
    pass_("no page carries a /Rotate flag")
else:
    fail_("a page is rotated rather than truly landscape")

# All three engines must agree on pagination.
for e in ("xelatex", "pdflatex"):
    try:
        s = ["L" if p.mediabox.width > p.mediabox.height else "P"
             for p in pypdf.PdfReader(f"out-{e}.pdf").pages]
        pass_(f"{e} matches lualatex pagination") if s == shapes else \
            fail_(f"{e} pagination {s} != lualatex {shapes}")
    except Exception as ex:
        fail_(f"{e} unreadable: {ex}")

text = subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-layout", "out-lualatex.pdf", "-"],
                      capture_output=True, encoding="utf-8").stdout

checks = [
    ("title block reads the experiment number", "Experiment No." in text and "N/A" not in text.split("Title of Experiment")[0]),
    ("footer strapline present",                "Department of Chemistry" in text),
    ("compound library resolved",               "1-Methylcyclo" in text and "?? unknown chemical" not in text),
    ("citations rendered, not literal",         "[@palleros2000]" not in text),
    ("bibliography generated",                  "Palleros" in text and "Wiley" in text),
    ("section numerals present",                "I." in text and "REFERENCES" in text.upper()),
    # v1.28.17: {#tbl:id} on a table's caption line becomes a \label (nulabreport.lua, Table)
    ("{#tbl:id} table label resolves",          re.search(r"collected in\s+Table \d", text) is not None and "??" not in text),
]
for name, ok in checks:
    pass_(name) if ok else fail_(name)

# Footer geometry, measured the same way the style's constants were derived.
# Reference: badge 0.43 in wide, bottom 0.49 in above the page edge. The
# original .dotx measurement was 0.6833 in; \LabFootBottom was deliberately
# reset to 0.49 in (== \LabHeaderTop) at the author's explicit request while
# finalising LR1-2 (2026-09-08) — a visual-balance choice trading a slightly
# wider x-vs-y margin asymmetry for a page that reads as vertically centred
# and a footnote area with real clearance (nulabreport.sty \S2, CHANGELOG
# v1.7.x). This assertion tracks that deliberate value, not the .dotx one.
# Detected by SHAPE, not colour — the badge is the only solid filled block in
# the footer band, so its columns carry a tall unbroken run of non-white pixels
# where text columns do not. That keeps the check valid for every colour scheme.
subprocess.run(["pdftoppm", "-r", "300", "-png", "-f", "1", "-l", "1",
                "out-lualatex.pdf", "pg"], check=True)
import glob
img = sorted(glob.glob("pg-*.png"))[0]
a = np.array(Image.open(img).convert("RGB")); H, W, _ = a.shape
# Only the footer band — above this the body text has columns dense enough to
# be mistaken for a filled block.
off = int(10.25 * 300)
sub = a[off:]
nonwhite = (sub < 240).any(axis=2)
def longest_run(colmask):
    best = run = 0
    for v in colmask:
        run = run + 1 if v else 0
        if run > best: best = run
    return best
runs = np.array([longest_run(nonwhite[:, x]) for x in range(W)])
solid = np.where((runs > 60) & (np.arange(W) > 6.4*300))[0]
if len(solid) == 0:
    fail_("page badge not found in the footer")
else:
    x0, x1 = solid.min(), solid.max()
    rows = np.where(nonwhite[:, x0:x1+1].all(axis=1))[0]
    wid = (x1 - x0 + 1) / 300
    gap = (H - 1 - (rows.max() + off)) / 300
    pass_(f"badge width {wid:.3f} in (want 0.430)") if abs(wid-0.43) < 0.02 else \
        fail_(f"badge width {wid:.3f} in, expected 0.430")
    pass_(f"footer sits {gap:.3f} in above the page edge (want 0.490)") if abs(gap-0.490) < 0.02 else \
        fail_(f"footer {gap:.3f} in above the page edge, expected 0.490")
    # the logo must land where the original raster did, whatever variant is used
    top = (a[:int(0.95*300)] < 245).any(axis=2)
    ly, lx = np.where(top)
    ref = dict(x0=1.0000, x1=2.6400, y0=0.4900, y1=0.8633)
    got = dict(x0=lx.min()/300, x1=lx.max()/300, y0=ly.min()/300, y1=ly.max()/300)
    off_by = max(abs(got[k]-ref[k]) for k in ref)
    pass_(f"logo matches the reference footprint (max {off_by:.4f} in off)") if off_by < 0.02 else \
        fail_(f"logo footprint off by {off_by:.4f} in: {got}")

sys.exit(1 if bad else 0)
PY
PYSTATUS=$?

echo
echo "== v1.5+ feature checks =="
need_py "v1.5+ feature checks" pypdf
python3 - <<'PY'
import sys, warnings, subprocess
warnings.filterwarnings("ignore")
import pypdf

bad = []
def pass_(m): print(f"  ok   {m}")
def fail_(m): print(f"  FAIL {m}"); bad.append(m)

def text_of(pdf):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-layout", pdf, "-"],
                          capture_output=True, encoding="utf-8").stdout

# --- plots.pdf: sidefigure/chemfig, IR single/compare/stack/page, ---
# --- chromatogram/stack, a custom \labdefineplotkind kind.        ---
try:
    t = text_of("plots.pdf")
    n = len(pypdf.PdfReader("plots.pdf").pages)
    checks = [
        ("sidefigure caption present (KHP)",        "KHP" in t),
        ("all 8 figures numbered in source order",
            all(f"Figure {i}." in t for i in range(1, 9))),
        ("irspectrumpage shipped its own page (>=6 pages)", n >= 6),
        ("built-in titration plot kind (v1.22.0) rendered",   "titration" in t
            and "Equivalence point" in t),
    ]
    for name, ok in checks:
        pass_(name) if ok else fail_(name)
except Exception as ex:
    fail_(f"plots.pdf unreadable: {ex}")

# --- prelab.pdf: prelab mode, \procstep (every key), ---
# --- \prelabphysical/\prelabhazards.                  ---
try:
    t = text_of("prelab.pdf")
    checks = [
        ("prelabphysical/prelabhazards tables present",
            "Physical properties" in t and "Flammability and hazards" in t),
        ("procstep Obs/Time lines present", "Obs:" in t and "Time:" in t),
        ("procstep noobs/notime actually suppressed the Obs/Time lines",
            "Obs:" not in t[t.index("Into a 125"):t.index("Titrate with NaOH")]),
        ("procstep optional fields present (expected/photo/mass/yield/blank/extra)",
            all(s in t for s in ("Expected:", "Photo?", "Mass:", "%yield:",
                                   "Blank/control:", "pH before", "pH after"))),
        ("procstep obslabel/timelabel override applied",
            "Colour change:" in t and "Burette reading:" in t),
        ("proccleanup line present", "Cleaning up" in t),
        ("no title page furniture (prelab default) -- no Name/Date Performed block",
            "Date Performed" not in t),
    ]
    for name, ok in checks:
        pass_(name) if ok else fail_(name)
except Exception as ex:
    fail_(f"prelab.pdf unreadable: {ex}")

# --- peer.pdf: furniture=false + captions=bare, a genuinely landscape ---
# --- page with no extra blank page (the \S4.9 height/margin trap).    ---
try:
    r = pypdf.PdfReader("peer.pdf")
    pass_("peer-share handout is exactly one page") if len(r.pages) == 1 else \
        fail_(f"peer-share handout is {len(r.pages)} pages, want 1 "
              f"(the \\S4.9 landscape-height/margin trap, most likely)")
    p = r.pages[0]
    landscape = p.mediabox.width > p.mediabox.height
    pass_("peer-share page is genuinely landscape") if landscape else \
        fail_("peer-share page is not landscape")
    pass_("peer-share page carries no /Rotate flag") if p.get("/Rotate") in (None, 0) else \
        fail_("peer-share page is rotated rather than truly landscape")
    t = text_of("peer.pdf")
    pass_("bare caption text present, unnumbered") if "Unknown 1" in t else \
        fail_("bare caption text missing")
    pass_("furniture=false suppressed the footer") if "Department of Chemistry" not in t else \
        fail_("footer strapline present despite furniture=false")
except Exception as ex:
    fail_(f"peer.pdf unreadable: {ex}")

sys.exit(1 if bad else 0)
PY
PYSTATUS2=$?

echo
echo "== overlay mode and colour keys (v1.25.0) =="
# Builds two of examples/tex/'s standalone demos. The check is on what the PDF
# DRAWS, not on pixels (which move with the font): every text-show operation
# is attributed to the fill colour in force, and the count of nuirred ones is
# exact. ir-overlay-demo.tex has 3+2+2+5+3 nuirred things drawn as TEXT (the
# red trace's labels, Figure 4's label color=nuirred, Figure 5's bottom
# panel); if overlay colours came out as "the last trace's colour" (the first
# bug this had, found by eye) the count is far higher, and if the palette is
# not applied it is far lower. ir-spectrum-demo.tex names no colour at all and
# must draw NO nuirred text: the defaults (nuirred line, plain labels) held.
cp "$HERE"/examples/tex/{ir-overlay-demo.tex,ir-spectrum-demo.tex,ch1_shifted_demo.csv} .
for d in ir-overlay-demo ir-spectrum-demo; do
  if ! have_font "STIX Two Math"; then
    sed -i.bak 's/^\\usepackage\[orgchem\]{nulabreport}$/&\n\\labsetup{mathfont=TeX Gyre Termes Math}/' "$d.tex" && rm -f "$d.tex.bak"
  fi
  # shellcheck disable=SC2015  # Report failure if the check or its output fails.
  lualatex -interaction=nonstopmode -halt-on-error "$d.tex" > "$d.txt" 2>&1 \
    && pass "$d builds" || { fail "$d builds"; grep -m3 '^!' "$d.txt"; }
done
need_py "overlay mode and colour keys" pypdf
python3 - <<'PY'
import sys, warnings
warnings.filterwarnings("ignore")
import pypdf
from pypdf.generic import ContentStream

bad = []
def pass_(m): print(f"  ok   {m}")
def fail_(m): print(f"  FAIL {m}"); bad.append(m)

NUIRRED = (0.69, 0.227, 0.18)      # B03A2E
NUGOLD  = (0.878, 0.694, 0.329)    # E0B154

def colours(pdf):
    """({fill colour: text-show ops}, {stroke colour: stroked paths}) over all pages."""
    r = pypdf.PdfReader(pdf)
    txt, strk = {}, {}
    for page in r.pages:
        fill, stroke, stack = (0.0, 0.0, 0.0), None, []
        for ops, op in ContentStream(page.get_contents(), r).operations:
            if op == b"q": stack.append((fill, stroke))
            elif op == b"Q" and stack: fill, stroke = stack.pop()
            elif op == b"rg": fill = tuple(round(float(x), 3) for x in ops)
            elif op == b"g": fill = (round(float(ops[0]), 3),) * 3
            elif op == b"RG": stroke = tuple(round(float(x), 3) for x in ops)
            elif op == b"G": stroke = (round(float(ops[0]), 3),) * 3
            elif op in (b"Tj", b"TJ"): txt[fill] = txt.get(fill, 0) + 1
            elif op in (b"S", b"s"): strk[stroke] = strk.get(stroke, 0) + 1
    return txt, strk

try:
    txt, strk = colours("ir-overlay-demo.pdf")
    n = txt.get(NUIRRED, 0)
    pass_("overlay/colour demo: 15 nuirred text runs (each trace's labels in its own colour)") \
        if n == 15 else fail_(f"overlay/colour demo: {n} nuirred text runs, want 15")
    pass_("overlay: a per-panel trace color (nugold) reached the page") \
        if strk.get(NUGOLD, 0) >= 1 else fail_("overlay: no nugold stroke -- trace color= ignored")
    t = pypdf.PdfReader("ir-overlay-demo.pdf")
    body = "\n".join(p.extract_text() for p in t.pages)
    pass_("overlay demo: all 5 figures numbered") \
        if all(f"Figure {i}." in body for i in range(1, 6)) else fail_("overlay demo: a figure is missing")
except Exception as ex:
    fail_(f"ir-overlay-demo.pdf unreadable: {ex}")

try:
    txt, strk = colours("ir-spectrum-demo.pdf")
    n = txt.get(NUIRRED, 0)
    pass_("existing IR macros: no colour named -> no nuirred label text (defaults unchanged)") \
        if n == 0 else fail_(f"existing IR macros drew {n} nuirred text runs; want 0")
    pass_("existing IR macros: the line is still nuirred") \
        if strk.get(NUIRRED, 0) >= 1 else fail_("existing IR macros: no nuirred stroke")
except Exception as ex:
    fail_(f"ir-spectrum-demo.pdf unreadable: {ex}")

sys.exit(1 if bad else 0)
PY
PYSTATUS3=$?

finish_slow 'split-file reports' section_parts parts

finish_slow 'templates and snippets' section_templates templates

finish_slow 'plot cache' section_plotcache plotcache

echo
[ -s "$WORK/failures" ] && FAILED=1
echo "($MODE run, ${SECONDS}s)"
if [ $FAILED -eq 0 ] && [ $PYSTATUS -eq 0 ] && [ $PYSTATUS2 -eq 0 ] && [ $PYSTATUS3 -eq 0 ]; then
  echo "All checks passed."
  [ -n "$HAVE_SNAP" ] && python3 "$SMOKE_HASH" record "$WORK/inputs.json" "$LEVEL"
  exit 0
else
  echo "Something failed — see above. The working directory was $WORK (now removed);"
  echo "re-run with 'trap - EXIT' commented in to keep it for inspection."
  exit 1
fi
