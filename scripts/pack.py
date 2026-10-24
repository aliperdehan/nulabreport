#!/usr/bin/env python3
"""Zip nulabreport small, for a classmate or an AI agent.

  python3 scripts/pack.py                         the package only, ~0.7 MB
  python3 scripts/pack.py --with tools,manual     ... plus those groups
  python3 scripts/pack.py --all                   every group (still no .git, backups, _superseded)
  python3 scripts/pack.py --list                  groups, file counts, sizes, what is on
  python3 scripts/pack.py -o ~/Desktop/nr.zip     choose the output (default ~/Downloads/nulabreport-vX.Y.Z.zip)

What goes in is what git would see: tracked files and new files that are not
ignored, read from the working folder (so uncommitted edits are packed, and
pubchem/'s JSON, the CRC text and the SDS PDFs, which are ignored, never are).

Groups (a top-level folder name is its own group; `--list` shows them):
  core        always: the .sty, .lua, .csl, chemicals.tex, nulab.bib, the yaml and
              tex templates, scripts/ (install.sh, update.py), assets/, office/
  claude      on:  CLAUDE.md files (the root one, plus one for each folder that is in)
  changelog   off: docs/CHANGELOG.md
  manual      off: docs/nulabreport-manual.pdf
  docs        off: the rest of docs/ (manual source, figures, notes)
  tools       off: tools/ (IR, GC, digitising scripts)
  templates   off: templates/ (a skeleton per course)
  examples    off: examples/ (demo PDFs and their sources)
  dependencies off: smoke tests, sample reports
  pubchem     off: pubchem/'s scripts and docs (no data)

Never packed: .git, dotfiles, backups/, anything under _superseded/, __pycache__,
*.zip, and this script. The archive holds one folder, nulabreport/, and a short
PACKED.txt saying what was left out.
"""

import argparse
import datetime
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent      # the package folder, one above scripts/
ALWAYS = "core"
DEFAULT_ON = {"core", "claude"}
NEVER_DIRS = {"backups", "backup", "_superseded", "__pycache__"}
NEVER_FILES = {"pack.py", "make-genchem-metadata.py"}      # the maintainer's own scripts (scripts/ itself is core)
DOC_GROUPS = {"CHANGELOG.md": "changelog", "nulabreport-manual.pdf": "manual"}
CORE_DIRS = {"assets", "office", "scripts"}


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=HERE, check=True, capture_output=True, text=True).stdout
    return sorted({p for p in out.split("\0") if p})


def classify(rel: str):
    """(group, is_claude_md) of a path, or (None, False) for a path never packed."""
    parts = rel.split("/")
    if (any(p.startswith(".") or p in NEVER_DIRS for p in parts)
            or parts[-1] in NEVER_FILES or parts[-1].endswith(".zip")):
        return None, False
    is_claude = parts[-1] == "CLAUDE.md"
    if len(parts) == 1:
        return ("claude" if is_claude else ALWAYS), is_claude
    top = parts[0]
    if top == "docs":
        return DOC_GROUPS.get(parts[-1], "docs") if len(parts) == 2 else "docs", is_claude
    return (ALWAYS if top in CORE_DIRS else top), is_claude


def select(rel: str, groups: set):
    group, is_claude = classify(rel)
    if group is None:
        return None
    if group == "claude":  # the root CLAUDE.md
        return group if "claude" in groups else None
    if group not in groups and group != ALWAYS:
        return None
    if is_claude and "claude" not in groups:
        return None
    return group


def version():
    m = re.search(r"\\ProvidesPackage\{nulabreport\}\[\S+ v([\d.]+)",
                  (HERE / "nulabreport.sty").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def human(n: int) -> str:
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{max(n // 1000, 1)} KB"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--with", dest="extra", default="",
                    help="comma-separated groups to add (see --list)")
    ap.add_argument("--all", action="store_true", help="every group")
    ap.add_argument("--list", action="store_true", help="show groups and exit")
    a = ap.parse_args()

    files = [p for p in tracked_files()
             if (HERE / p).is_file() and not (HERE / p).is_symlink()]
    known = {classify(p)[0] for p in files} - {None}
    known |= {"claude"}
    if a.all:
        groups = set(known)
    else:
        groups = set(DEFAULT_ON) | {g for g in a.extra.split(",") if g}
        bad = groups - known
        if bad:
            sys.exit(f"unknown group(s): {', '.join(sorted(bad))}; try --list")

    if a.list:
        every = {g: [0, 0] for g in sorted(known)}
        for p in files:
            g, _ = classify(p)
            if g:
                every[g][0] += 1
                every[g][1] += (HERE / p).stat().st_size
        for g, (n, size) in every.items():
            print(f"  {'on ' if g in groups else 'off'}  {g:<13}{n:>4} files  {human(size):>8}")
        return

    chosen = [(p, select(p, groups)) for p in files]
    chosen = [(p, g) for p, g in chosen if g]
    ver = version()
    out = (a.output or Path.home() / "Downloads" / f"nulabreport-v{ver}.zip").expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    left = sorted(known - groups - {"claude"})
    note = (f"nulabreport v{ver}, packed {datetime.date.today()} by pack.py.\n"
            f"Groups in: {', '.join(sorted(groups | {ALWAYS}))}.\n"
            f"Left out: {', '.join(left) or 'nothing'}, and the PubChem/CRC/SDS data.\n"
            "CLAUDE.md and the manual may mention folders that are not in this zip.\n")
    raw = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p, _ in chosen:
            z.write(HERE / p, f"nulabreport/{p}")
            raw += (HERE / p).stat().st_size
        z.writestr("nulabreport/PACKED.txt", note)
    shown = str(out).replace(str(Path.home()), "~", 1)
    print(f"{shown}: {len(chosen)} files, {human(raw)} -> {human(out.stat().st_size)}")
    print(f"groups: {', '.join(sorted(groups | {ALWAYS}))}")


if __name__ == "__main__":
    main()
