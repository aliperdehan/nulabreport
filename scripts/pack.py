#!/usr/bin/env python3
"""Zip nulabreport small, for a classmate or an AI agent.

  python3 scripts/pack.py                         the package only, ~0.7 MB
  python3 scripts/pack.py --with examples,manual     ... plus those groups
  python3 scripts/pack.py --all                   every group (still no .git, backups, _superseded)
  python3 scripts/pack.py --with examples --keep-symlinks   keep internal links (smaller archive)
  python3 scripts/pack.py --list                  groups, file counts, sizes, what is on
  python3 scripts/pack.py --irspec FILE           bundle this irspec.sty (default: the one kpsewhich finds)
  python3 scripts/pack.py --no-irspec             do not bundle irspec.sty
  python3 scripts/pack.py -o ~/Desktop/nr.zip     choose the output (default ~/Downloads/nulabreport-vX.Y.Z.zip)

What goes in is what git would see: tracked files and new files that are not
ignored, read from the working folder (so uncommitted edits are packed, and
pubchem/'s JSON, the CRC text and the SDS PDFs, which are ignored, never are).
Internal symlinks become real files/folders by default. --keep-symlinks stores
relative symlinks instead and includes their targets, even from other groups.
Absolute internal links are made relative in that mode. Links outside the
repository, broken links and unshareable targets are refused before writing.

Groups (a top-level folder name is its own group; `--list` shows them):
  core        always: package/ (including nulabreport.kit and its helper blocks),
              templates/preamble.tex and scripts/ (install.sh, update.py)
  claude      on:  CLAUDE.md files (the root one, plus one for each folder that is in)
  changelog   off: CHANGELOG.md
  manual      off: docs/nulabreport-manual.pdf
  docs        off: the rest of docs/ (manual source, figures, notes)
  templates   off: templates/ (a skeleton per course)
  examples    off: examples/ (demo PDFs and their sources)
  dependencies off: tests/ (smoke tests and sample reports), vendor/ (fonts and chemfig)
  pubchem     off: package/library/pubchem/'s scripts and docs (no data)

irspec.sty: nulabreport 2 loads it (it is irspec's own package, not part of this repository), so the archive
carries the copy that kpsewhich finds (or --irspec FILE) as package/irspec/irspec.sty, and PACKED.txt says which
version. A later fetch mechanism will pick the newest of the bundled, fetched and installed copies (decision D219).

Never packed: .git, dotfiles, backups/, anything under _superseded/, __pycache__,
*.zip, and this script. The archive holds one folder, nulabreport/, and a short
PACKED.txt saying what was left out.
"""

import argparse
import datetime
import os
import re
import stat
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path, PureWindowsPath

HERE = Path(__file__).resolve().parent.parent      # the package folder, one above scripts/
ALWAYS = "core"
DEFAULT_ON = {"core", "claude"}
NEVER_DIRS = {"backups", "backup", "_superseded", "__pycache__"}
NEVER_FILES = {"pack.py", "make-genchem-metadata.py"}      # the maintainer's own scripts (scripts/ itself is core)
CORE_DIRS = {"package", "scripts"}


def find_irspec(explicit):
    """The irspec.sty to bundle: the file named, else the one TeX finds. Returns (path, version text)."""
    if explicit:
        path = Path(explicit).expanduser()
    else:
        try:
            found = subprocess.run(["kpsewhich", "irspec.sty"], capture_output=True, text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            found = ""
        path = Path(found) if found else None
    if path is None or not path.is_file():
        return None, ""
    match = re.search(r"\\ProvidesPackage\{irspec\}\[([^\]]*)\]", path.read_text(encoding="utf-8", errors="replace"))
    return path, match.group(1) if match else "unknown version"


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=HERE, check=True, capture_output=True, text=True).stdout
    files = {p for p in out.split("\0") if p}
    # The manual PDF is a build output (docs/build-manual.sh makes it) and git ignores it;
    # pack it when it exists.
    if (HERE / "docs" / "nulabreport-manual.pdf").is_file():
        files.add("docs/nulabreport-manual.pdf")
    return sorted(files)


def classify(rel: str):
    """(group, is_claude_md) of a path, or (None, False) for a path never packed."""
    parts = rel.split("/")
    # These checked-in kit settings travel with the optional course templates.
    if (len(parts) == 4 and parts[0] == "templates"
            and parts[1] in {"CHEM212L", "CHEM220L"} and parts[2] == ".pdfmd"
            and parts[3] in {"config.yaml", "metadata.yaml"}):
        return "templates", False
    if (any(p.startswith(".") or p in NEVER_DIRS for p in parts)
            or parts[-1] in NEVER_FILES or parts[-1].endswith(".zip")):
        return None, False
    is_claude = parts[-1] == "CLAUDE.md"
    if rel == "CHANGELOG.md":
        return "changelog", is_claude
    if len(parts) == 1 or rel == "templates/preamble.tex":
        return ("claude" if is_claude else ALWAYS), is_claude
    top = parts[0]
    if parts[:3] == ["package", "library", "pubchem"]:
        return "pubchem", is_claude
    if top in {"tests", "vendor"}:
        return "dependencies", is_claude
    if top == "docs":
        return ("manual" if rel == "docs/nulabreport-manual.pdf" else "docs"), is_claude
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
                  (HERE / "package/nulabreport.sty").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def human(n: int) -> str:
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{max(n // 1000, 1)} KB"


def internal_relative(candidate, root):
    """Compare drive and UNC paths in the same namespace as os.readlink."""
    def ordinary(path):
        if isinstance(path, PureWindowsPath) and path.drive.startswith("\\\\?\\"):
            name = str(path)[4:]
            if name[:4].upper() == "UNC\\":
                name = "\\\\" + name[4:]
            return PureWindowsPath(name)
        return path

    return ordinary(candidate).relative_to(ordinary(root))


def resolve_internal(rel):
    """Resolve each link hop inside HERE; never inspect a target outside it.

    Also return intermediate links and their resolved targets, so preserving
    a chain can include all its dependencies without relying on group selection.
    Path.resolve() alone would miss a chain that leaves the tree and returns.
    """
    links = {}

    def walk(parts, active):
        current = HERE
        for part in parts:
            if part == "..":
                if current == HERE:
                    raise ValueError(f"{rel}: symlink points outside the repository")
                current = current.parent
                continue
            current = current / part
            if current.is_symlink():
                if current in active:
                    raise ValueError(f"{rel}: cyclic symlink at {current.relative_to(HERE)}")
                target = Path(os.readlink(current))
                candidate = target if target.is_absolute() else current.parent / target
                try:
                    relative = internal_relative(candidate, HERE)
                except ValueError:
                    raise ValueError(f"{rel}: symlink points outside the repository") from None
                resolved = walk(relative.parts, active | {current})
                # Only resolve after checking each hop, including any .. components.
                try:
                    internal_relative(resolved.resolve(), HERE.resolve())
                except ValueError:
                    raise ValueError(f"{rel}: symlink points outside the repository") from None
                links[current] = resolved
                current = resolved
        return current

    return walk(Path(rel).parts, set()), links


def archive_entries(files, chosen, keep_symlinks):
    """Plan the whole archive before opening it, using only packable git paths."""
    available = {p for p in files if classify(p)[0] is not None}
    children = defaultdict(set)
    for rel in available:
        path = Path(rel)
        for parent in path.parents:
            children[parent].add(path)
            path = parent
    entries = {}

    def add(rel, arc, ancestors=()):
        if arc in entries or arc + "/" in entries:
            return
        source = HERE / rel
        if classify(rel)[0] is None or (source.is_symlink() and rel not in available):
            raise ValueError(f"{rel}: symlink dependency is excluded from packing")
        target, links = resolve_internal(rel)
        target_rel = target.relative_to(HERE).as_posix()
        if not target.exists():
            raise ValueError(f"{rel}: missing symlink target")
        if (classify(target_rel)[0] is None
                or (not target.is_dir() and target_rel not in available)):
            raise ValueError(f"{rel}: target {target_rel} is excluded from packing")
        if keep_symlinks and source.is_symlink():
            text = os.readlink(source)
            if Path(text).is_absolute():
                text = Path(os.path.relpath(target, source.parent)).as_posix()
            entries[arc] = (source, text)
            for link, resolved in links.items():
                link_rel = link.relative_to(HERE).as_posix()
                add(link_rel, link_rel)
                resolved_rel = resolved.relative_to(HERE).as_posix()
                add(resolved_rel, resolved_rel)
        elif target.is_dir():
            if target in ancestors:
                raise ValueError(f"{rel}: directory symlink cycle while materialising {arc}")
            entries[arc + "/"] = (target, None)
            for child in sorted(children[Path(target_rel)]):
                add(child.as_posix(), f"{arc}/{child.name}", ancestors + (target,))
        else:
            entries[arc] = (target, None)

    for rel in chosen:
        add(rel, rel)
    return entries


def write_entries(archive, entries):
    raw = 0
    for rel, (source, link) in sorted(entries.items()):
        name = f"nulabreport/{rel}"
        if link is not None:
            info = zipfile.ZipInfo(name)
            info.create_system = 3  # Unix mode bits identify a symlink in ZIP.
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            data = os.fsencode(link)
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
            raw += len(data)
        else:
            archive.write(source, name)
            if not rel.endswith("/"):
                raw += source.stat().st_size
    return raw


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--with", dest="extra", default="",
                    help="comma-separated groups to add (see --list)")
    ap.add_argument("--all", action="store_true", help="every group")
    ap.add_argument("--keep-symlinks", action="store_true",
                    help="store internal relative symlinks and include their targets (smaller); "
                         "default: materialise real files/folders; outside links are refused")
    ap.add_argument("--list", action="store_true", help="show groups and exit")
    ap.add_argument("--irspec", metavar="FILE", help="the irspec.sty to bundle (default: the one kpsewhich finds)")
    ap.add_argument("--no-irspec", action="store_true", help="do not bundle irspec.sty")
    a = ap.parse_args()

    files = [p for p in tracked_files()
             if (HERE / p).is_symlink() or (HERE / p).is_file()]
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
                path = HERE / p
                every[g][1] += path.lstat().st_size if path.is_symlink() else path.stat().st_size
        for g, (n, size) in every.items():
            print(f"  {'on ' if g in groups else 'off'}  {g:<13}{n:>4} files  {human(size):>8}")
        return

    chosen = [p for p in files if select(p, groups)]
    try:
        entries = archive_entries(files, chosen, a.keep_symlinks)
    except (ValueError, OSError) as error:
        sys.exit(f"cannot pack: {error}")
    ver = version()
    out = (a.output or Path.home() / "Downloads" / f"nulabreport-v{ver}.zip").expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    irspec_path, irspec_version = (None, "") if a.no_irspec else find_irspec(a.irspec)
    if irspec_path is None and not a.no_irspec:
        sys.exit("cannot pack: no irspec.sty found (pip install irspec; irspec tex link), or name one with "
                 "--irspec FILE, or leave it out with --no-irspec")
    irspec_line = (f"irspec.sty bundled as package/irspec/irspec.sty: {irspec_version}.\n" if irspec_path
                   else "irspec.sty NOT bundled: install irspec (irspec tex link) before building.\n")
    left = sorted(known - groups - {"claude"})
    link_note = ("Symlinks kept relative; their packable targets are included even from groups left out."
                 if a.keep_symlinks else "Internal symlinks materialised as real files/folders.")
    note = (f"nulabreport v{ver}, packed {datetime.date.today()} by pack.py.\n"
            f"Groups in: {', '.join(sorted(groups | {ALWAYS}))}.\n"
            f"Left out: {', '.join(left) or 'nothing'}, and the PubChem/CRC/SDS data.\n"
            f"{irspec_line}"
            f"{link_note}\n"
            "CLAUDE.md and the manual may mention folders that are not in this zip.\n")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        raw = write_entries(z, entries)
        if irspec_path:
            z.write(irspec_path, "nulabreport/package/irspec/irspec.sty")
        z.writestr("nulabreport/PACKED.txt", note)
    shown = str(out).replace(str(Path.home()), "~", 1)
    count = sum(not p.endswith("/") for p in entries)
    print(f"{shown}: {count} files, {human(raw)} -> {human(out.stat().st_size)}")
    print(f"groups: {', '.join(sorted(groups | {ALWAYS}))}")


if __name__ == "__main__":
    main()
