#!/usr/bin/env python3
"""nulabreport update helper -- move to a new release without losing your own
compound library or bibliography.

Your `chemicals.tex` and `nulab.bib` are YOUR data: you have added compounds
and sources that the package does not have. A new release also adds compounds
and sources. This script merges the two *entry by entry* and never overwrites
anything of yours:

    entry only in your file        kept, untouched
    entry only in the release      appended to the end of your file
    entry in both, same content    nothing to do
    entry in both, different       if you have NOT edited it since the last
                                   sync, the release's correction replaces it;
                                   if you HAVE (or there is no earlier sync to
                                   compare with), YOUR version is kept, the
                                   difference is reported, and you may take
                                   the release's with --take ID

Every command is a DRY RUN until you add --apply. Every write is preceded by a
timestamped backup in a `nulab-backups/` folder beside the file.

    python3 scripts/update.py status                 what is installed, is there news
    python3 scripts/update.py pull                   preview a package update (git)
    python3 scripts/update.py pull --apply           do it
    python3 scripts/update.py pull --from DIR        same, from an unzipped release
    python3 scripts/update.py sync ~/reports         preview merging the release's
                                             chemicals/bib into every copy
                                             found under ~/reports
    python3 scripts/update.py sync ~/reports --apply
    python3 scripts/update.py sync . --apply --take acetanilide,water
    python3 scripts/update.py sync . --apply --fix-lua   replace a copied
                                             nulabreport.lua with a symlink

Standard library only; Python 3.8+.
"""
import argparse
import datetime
import difflib
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent      # the package folder, one above scripts/
STYLE = "package/nulabreport.sty"
KIT = "package/nulabreport.kit"
LEGACY_HELPER = "package/nulabreport-pdfmd.yaml"
FILTER = "package/metadata/nulabreport.lua"
CHANGELOG_PATHS = ("CHANGELOG.md", "docs/CHANGELOG.md")
LIBRARY = Path("package/library")
LIBS = ("chemicals.tex", "nulab.bib")          # user-owned data
LIB_PATHS = tuple((LIBRARY / name).as_posix() for name in LIBS)
SYNC_RECORD = ".nulabreport-sync.json"
BACKUP_DIR = "nulab-backups"
# never copied by `pull --from`: user data, and dev-only material
SKIP_ON_OVERLAY = {".git", "_superseded", "backups", "backup", "__pycache__",
                   ".DS_Store", "CLAUDE.md", "LOCAL-NOTES.md", *LIBS}
SKIP_SCAN_DIRS = {".git", "_superseded", "backups", "backup", BACKUP_DIR,
                  "__pycache__", "node_modules"}

G, R, Y, D, O = "\033[32m", "\033[31m", "\033[33m", "\033[2m", "\033[0m"
if not sys.stdout.isatty():
    G = R = Y = D = O = ""


def ok(m):   print(f"  {G}ok{O}    {m}")
def warn(m): print(f"  {Y}note{O}  {m}")
def bad(m):  print(f"  {R}FAIL{O}  {m}")
def info(m): print(f"  {D}{m}{O}")


def stamp():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


# --------------------------------------------------------------------------
#  Parsing: a library file is a run of independent entries
# --------------------------------------------------------------------------
class Entry:
    def __init__(self, key, start, end, text, norm):
        self.key, self.start, self.end, self.text, self.norm = \
            key, start, end, text, norm


def _close_brace(text, i, tex_comments):
    """text[i] == '{'. Index just past the matching '}', or -1."""
    depth, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "%" and tex_comments:
            while i < n and text[i] != "\n":
                i += 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def _with_leading_comments(text, start, floor):
    """Pull the contiguous %-comment lines directly above an entry into it."""
    pos = start
    while pos > floor:
        prev_start = text.rfind("\n", 0, pos - 1) + 1
        if prev_start >= floor and text[prev_start:pos - 1].lstrip().startswith("%"):
            pos = prev_start
        else:
            break
    return pos


def _norm(block, tex_comments):
    if tex_comments:
        block = re.sub(r"(?<!\\)%.*", "", block)
    else:
        block = re.sub(r"(?m)^\s*%.*$", "", block)
    return re.sub(r"\s+", " ", block).strip()


def parse(text, kind):
    """kind: 'chem' (possibly indented \\DeclareChemical) or 'bib'
    (@type{key, ...}). Duplicate keys are invalid, even if identical."""
    tex = kind == "chem"
    pat = (re.compile(r"(?m)^[ \t]*\\DeclareChemical\s*\{([^}]+)\}\s*(?=\{)") if tex
           else re.compile(r"(?m)^@(\w+)\s*\{\s*([^,\s{}]+)\s*,"))
    out, pos = [], 0
    seen = set()
    for m in pat.finditer(text):
        if m.start() < pos:
            continue
        if tex:
            key = m.group(1).strip()
            brace = m.end()
        else:
            if m.group(1).lower() in ("comment", "string", "preamble"):
                continue
            key = m.group(2)
            brace = text.index("{", m.start())
        end = _close_brace(text, brace, tex)
        if end < 0:
            raise ValueError(f"unbalanced braces in entry '{key}'")
        if key in seen:
            raise ValueError(f"duplicate key '{key}' in {kind} library")
        seen.add(key)
        first = _with_leading_comments(text, m.start(), pos)
        body = text[m.start():end]
        out.append(Entry(key, first, end, text[first:end], _norm(body, tex)))
        pos = end
    return out


def kind_of(path):
    return "chem" if Path(path).name == "chemicals.tex" else "bib"


def entry_hashes(text, kind):
    import hashlib
    return {e.key: hashlib.sha1(e.norm.encode()).hexdigest()
            for e in parse(text, kind)}


def plan_merge(mine_text, up_text, kind, base=None):
    """base: {key: hash} of the release entries as of the last sync (or of
    git's HEAD), so an entry the user never touched can follow a release
    correction while one they edited is left alone."""
    import hashlib
    base = base or {}
    mine, up = parse(mine_text, kind), parse(up_text, kind)
    mk = {e.key: e for e in mine}
    uk = {e.key: e for e in up}
    update, differ = [], []
    for e in up:
        m = mk.get(e.key)
        if m is None or m.norm == e.norm:
            continue
        if base.get(e.key) == hashlib.sha1(m.norm.encode()).hexdigest():
            update.append((m, e))          # untouched by you: release wins
        else:
            differ.append((m, e))          # you edited it (or unknown): yours
    return {
        "missing": [e for e in up if e.key not in mk],
        "update": update,
        "differ": differ,
        "mine_only": [e for e in mine if e.key not in uk],
        "same": sum(1 for e in up if e.key in mk and mk[e.key].norm == e.norm),
        "mine": len(mine),
    }


def apply_merge(mine_text, plan, take, version):
    """mine + release-only entries appended; --take ids replaced in place."""
    text = mine_text
    # replace taken entries from the end so earlier spans stay valid
    repl = sorted(([(m, u) for m, u in plan["differ"] if m.key in take]
                   + plan["update"]),
                  key=lambda mu: mu[0].start, reverse=True)
    for m, u in repl:
        text = text[:m.start] + u.text + text[m.end:]
    if plan["missing"]:
        head = (f"\n% ---- added by nulabreport update ({version}, "
                f"{datetime.date.today().isoformat()}) ----\n\n")
        text = text.rstrip("\n") + "\n" + head + \
            "\n\n".join(e.text.strip("\n") for e in plan["missing"]) + "\n"
    return text


def backup(path):
    dest_dir = Path(path).parent / BACKUP_DIR
    dest_dir.mkdir(exist_ok=True)
    dest = dest_dir / f"{Path(path).name}.{stamp()}"
    n = 1
    while dest.exists():            # two writes inside one second
        n += 1
        dest = dest_dir / f"{Path(path).name}.{stamp()}-{n}"
    shutil.copy2(path, dest)
    return dest


def package_version(root=PKG, text=None):
    if text is None:
        try:
            text = (Path(root) / STYLE).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
    m = re.search(r"\\ProvidesPackage\{nulabreport\}\[[^\]]*?\bv(\d+\.\d+\.\d+)", text)
    return m.group(1) if m else None


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def read_changelog(root):
    for name in CHANGELOG_PATHS:
        try:
            return (root / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            continue
    return ""


def changelog_digest(since, upto, changelog_text=None):
    """Headline + first line of each bullet for versions in (since, upto]."""
    try:
        text = changelog_text or read_changelog(PKG)
    except OSError:
        return []
    out, cur, take = [], None, False
    for line in text.splitlines():
        m = re.match(r"## v(\d+\.\d+\.\d+)\s*[—-]\s*(.*)", line)
        if m:
            v = m.group(1)
            take = vkey(since) < vkey(v) <= vkey(upto)
            if take:
                out.append(f"v{v} ({m.group(2).strip()})")
            continue
        if take and re.match(r"- \*\*", line):
            out.append("    " + re.sub(r"\*\*|`", "", line)[:118])
    return out


# --------------------------------------------------------------------------
#  Library reporting / merging
# --------------------------------------------------------------------------
def short_diff(a, b, limit=14):
    d = list(difflib.unified_diff(
        [l.rstrip() for l in a.text.splitlines()],
        [l.rstrip() for l in b.text.splitlines()],
        "yours", "release", lineterm="", n=0))[2:]
    lines = [f"        {l}" for l in d if not l.startswith("@@")]
    if len(lines) > limit:
        lines = lines[:limit] + [f"        ... ({len(lines) - limit} more lines)"]
    return "\n".join(lines)


TAKEN = set()   # --take ids that matched a differing entry somewhere


def sync_lib(mine_path, up_path, apply, take, version, verbose=True,
             base=None):
    kind = kind_of(mine_path)
    try:
        mine_text = Path(mine_path).read_text(encoding="utf-8")
        up_text = Path(up_path).read_text(encoding="utf-8")
        plan = plan_merge(mine_text, up_text, kind, base)
    except (ValueError, OSError) as e:
        bad(f"{mine_path}: {e}")
        return False
    what = "compounds" if kind == "chem" else "bib entries"
    print(f"  {mine_path}")
    print(f"      yours: {plan['mine']} {what}  |  identical: {plan['same']}  "
          f"|  only yours: {len(plan['mine_only'])}  "
          f"|  new in release: {len(plan['missing'])}  "
          f"|  corrected: {len(plan['update'])}  "
          f"|  differ: {len(plan['differ'])}")
    for e in plan["missing"][:60]:
        print(f"      {G}+{O} {e.key}")
    if len(plan["missing"]) > 60:
        print(f"      ... and {len(plan['missing']) - 60} more")
    for m, u in plan["update"]:
        print(f"      {G}^{O} {m.key}  (release corrected it; you had not "
              f"edited it)")
    for m, u in plan["differ"]:
        tag = "TAKE release" if m.key in take else "kept yours"
        print(f"      {Y}~{O} {m.key}  ({tag}; release differs)")
        if verbose and m.key not in take:
            print(short_diff(m, u))
    TAKEN.update(take & {m.key for m, _ in plan["differ"]})
    if not (plan["missing"] or plan["update"]
            or any(m.key in take for m, _ in plan["differ"])):
        return True
    if not apply:
        return True
    new_text = apply_merge(mine_text, plan, take, version)
    # verify before touching disk: every old key survives, new ones arrive
    try:
        after = {e.key for e in parse(new_text, kind)}
    except ValueError as e:
        bad(f"self-check failed for {mine_path}: {e} (nothing written)")
        return False
    want = {e.key for e in parse(mine_text, kind)} | \
           {e.key for e in plan["missing"]}
    if after != want:
        bad(f"self-check failed for {mine_path} (nothing written)")
        return False
    b = backup(mine_path)
    tmp = Path(str(mine_path) + ".tmp")
    tmp.write_text(new_text, encoding="utf-8")
    os.replace(tmp, mine_path)
    ok(f"written; previous copy saved as {b}")
    return True


# --------------------------------------------------------------------------
#  Finding the copies to sync
# --------------------------------------------------------------------------
def find_targets(paths):
    found = []
    for p in paths:
        p = Path(p).expanduser()
        if p.is_file():
            found.append(p)
            continue
        for dp, dn, fn in os.walk(p):
            dn[:] = [d for d in dn if d not in SKIP_SCAN_DIRS]
            if Path(dp).resolve() == PKG:
                dn[:] = []
                continue
            for f in fn:
                if f in LIBS or f == "nulabreport.lua":
                    found.append(Path(dp) / f)
    return sorted(set(found))


def load_record(folder):
    """What the release looked like when this folder was last synced."""
    try:
        return json.loads((folder / SYNC_RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def folder_of(path):
    return Path(path).parent


def cmd_sync(a):
    ver = package_version() or "?"
    targets = find_targets(a.paths or ["."])
    take = {t for t in (a.take or "").split(",") if t}
    print(f"\nRelease in {PKG}  (v{ver})  --  {'APPLY' if a.apply else 'dry run'}\n")
    if not targets:
        warn("no chemicals.tex / nulab.bib / nulabreport.lua copies found there")
        return 0
    touched, failures, synced = set(), 0, {}
    for t in targets:
        if t.name == "nulabreport.lua":
            if t.is_symlink():
                ok(f"{t}  (symlink -- always current)")
            elif filecmp.cmp(t, PKG / FILTER, shallow=False):
                warn(f"{t} is a copy identical to the package's; it will go "
                     f"stale -- use --fix-lua to replace it with a symlink")
            else:
                warn(f"{t} is a STALE COPY of the package's filter (a table "
                     f"style or fix you expect may not be applied)")
            if not t.is_symlink() and a.fix_lua:
                if a.apply:
                    b = backup(t)
                    t.unlink()
                    t.symlink_to(PKG / FILTER)
                    ok(f"replaced by symlink; old copy saved as {b}")
                else:
                    info("  would replace with a symlink (add --apply)")
            continue
        if t.is_symlink():
            ok(f"{t}  (symlink to {os.readlink(t)} -- nothing to merge)")
            continue
        if t.resolve() == (PKG / LIBRARY / t.name).resolve():
            continue
        rec = load_record(folder_of(t))
        base = rec.get("entries", {}).get(t.name)
        if not sync_lib(t, PKG / LIBRARY / t.name, a.apply, take, f"v{ver}",
                        verbose=not a.brief, base=base):
            failures += 1
        else:
            synced.setdefault(folder_of(t), {})[t.name] = entry_hashes(
                (PKG / LIBRARY / t.name).read_text(encoding="utf-8"), kind_of(t))
        touched.add(folder_of(t))
    if take - TAKEN:
        warn(f"--take: no differing entry named "
             f"{', '.join(sorted(take - TAKEN))} in any file scanned")
    # remember which release each folder was last synced against, and say
    # what changed since
    for f in sorted(touched):
        rec = load_record(f)
        last = rec.get("version")
        if last and package_version() and vkey(last) < vkey(ver):
            print(f"\n  What changed in the package since v{last} "
                  f"(last sync of {f}):")
            for l in changelog_digest(last, ver)[:60]:
                print(f"    {l}")
        if a.apply and not failures:
            rec["version"] = ver
            rec["date"] = datetime.date.today().isoformat()
            rec.setdefault("entries", {}).update(synced.get(f, {}))
            (f / SYNC_RECORD).write_text(json.dumps(rec, indent=0) + "\n", encoding="utf-8")
    if not a.apply:
        print(f"\n  {D}Nothing was changed. Re-run with --apply to write.{O}")
    return 1 if failures else 0


# --------------------------------------------------------------------------
#  Package status / pull
# --------------------------------------------------------------------------
def git(*args, check=False):
    return subprocess.run(["git", "-C", str(PKG), *args], text=True,
                          capture_output=True, check=check, encoding="utf-8")


def is_git():
    return (PKG / ".git").exists() and git("rev-parse").returncode == 0


def cmd_status(a):
    ver = package_version()
    print(f"\nnulabreport in {PKG}")
    ok(f"version {ver}")
    try:
        found = subprocess.run(["kpsewhich", "nulabreport.sty"], text=True,
                               capture_output=True).stdout.strip()
    except OSError:
        found = ""
    if not found:
        bad("LaTeX cannot find nulabreport.sty -- run: bash scripts/install.sh")
    elif Path(found).resolve() != PKG / STYLE:
        warn(f"LaTeX uses a DIFFERENT copy: {found}")
    else:
        ok("LaTeX resolves nulabreport.sty to this folder")
    if is_git():
        r = git("fetch", "--quiet")
        up = git("rev-parse", "--abbrev-ref", "@{u}")
        if r.returncode or up.returncode:
            warn("could not reach the remote (offline, or no upstream set)")
        else:
            behind = git("rev-list", "--count", "HEAD..@{u}").stdout.strip()
            ahead = git("rev-list", "--count", "@{u}..HEAD").stdout.strip()
            if behind == "0":
                ok("up to date with " + up.stdout.strip())
            else:
                remote_ver = package_version(text=git(
                    "show", f"@{{u}}:{STYLE}").stdout)
                warn(f"{behind} new commit(s) upstream (v{remote_ver}); "
                     f"run: python3 scripts/update.py pull")
            if ahead != "0":
                warn(f"{ahead} local commit(s) not on the remote")
    else:
        info("not a git checkout; update with: pull --from <unzipped release>")
    return 0


def _libs_changed_locally():
    r = git("status", "--porcelain", "--untracked-files=no")
    mod, other = [], []
    for line in r.stdout.splitlines():
        f = line[3:].strip()
        (mod if f in LIB_PATHS else other).append(f)
    return mod, other


def cmd_pull(a):
    ver = package_version()
    print(f"\nnulabreport in {PKG}  (v{ver})  --  "
          f"{'APPLY' if a.apply else 'dry run'}\n")
    if a.from_dir:
        return _pull_overlay(a, ver)
    if not is_git():
        bad("not a git checkout. Give an unzipped release: pull --from DIR")
        return 1
    if git("fetch", "--quiet").returncode or \
            git("rev-parse", "--abbrev-ref", "@{u}").returncode:
        bad("cannot fetch (offline, or the branch has no upstream)")
        return 1
    behind = int(git("rev-list", "--count", "HEAD..@{u}").stdout.strip() or 0)
    if behind == 0:
        ok("already up to date")
        return 0
    mod, other = _libs_changed_locally()
    if other:
        bad("you have edited package files; refusing to pull over them:")
        for f in other:
            print(f"        {f}")
        info("commit or stash them (or move the change into a report's own "
             "preamble.tex), then run this again")
        return 1
    new_ver = package_version(text=git("show", f"@{{u}}:{STYLE}").stdout)
    print(f"  {behind} new commit(s); v{ver} -> v{new_ver}\n")
    if ver and new_ver and vkey(ver) < vkey(new_ver):
        upstream_changelog = ""
        for path in CHANGELOG_PATHS:
            upstream_changelog = git("show", f"@{{u}}:{path}").stdout
            if upstream_changelog:
                break
        for l in changelog_digest(ver, new_ver, upstream_changelog)[:80]:
            print(f"    {l}")
        print()
    # what would happen to the two libraries kept inside the package folder
    for name in LIB_PATHS:
        if name in mod:
            up_text = git("show", f"@{{u}}:{name}").stdout
            plan = plan_merge((PKG / name).read_text(encoding="utf-8"), up_text, kind_of(name),
                              entry_hashes(git("show", f"HEAD:{name}").stdout,
                                           kind_of(name)))
            print(f"  {name} has your own edits: they will be kept. "
                  f"{len(plan['missing'])} new release entr"
                  f"{'y' if len(plan['missing']) == 1 else 'ies'} will be "
                  f"added, {len(plan['update'])} corrected entr"
                  f"{'y' if len(plan['update']) == 1 else 'ies'} you had not "
                  f"edited updated, {len(plan['differ'])} you edited left "
                  f"as yours.")
    if not a.apply:
        print(f"\n  {D}Nothing was changed. Re-run with --apply.{O}")
        return 0
    saved, bases = {}, {}
    for name in mod:
        saved[name] = (PKG / name).read_text(encoding="utf-8")
        bases[name] = entry_hashes(git("show", f"HEAD:{name}").stdout,
                                   kind_of(name))
        backup(PKG / name)
        git("checkout", "--", name)
    r = git("merge", "--ff-only", "@{u}")
    if r.returncode:
        for name, text in saved.items():
            (PKG / name).write_text(text, encoding="utf-8")
        bad("could not fast-forward (local commits?). Nothing lost:")
        print(r.stderr)
        return 1
    for name, text in saved.items():
        plan = plan_merge(text, (PKG / name).read_text(encoding="utf-8"), kind_of(name),
                          bases[name])
        (PKG / name).write_text(apply_merge(text, plan, set(),
                                            f"v{package_version()}"), encoding="utf-8")
        ok(f"{name}: your entries kept, release additions merged")
    ok(f"now at v{package_version()}")
    info("next: python3 scripts/update.py sync <your report folders> [--apply]")
    return 0


def _pull_overlay(a, ver):
    src = Path(a.from_dir).expanduser().resolve()
    if not (src / STYLE).exists():
        bad(f"{src} does not look like a release (no nulabreport.sty)")
        return 1
    new_ver = package_version(src)
    print(f"  from {src}  (v{new_ver})\n")
    if ver and new_ver and vkey(new_ver) < vkey(ver):
        bad(f"that release (v{new_ver}) is OLDER than the installed v{ver}")
        return 1
    changes = []
    for dp, dn, fn in os.walk(src):
        dn[:] = [d for d in dn if d not in SKIP_ON_OVERLAY]
        for f in fn:
            if f in SKIP_ON_OVERLAY:
                continue
            s = Path(dp) / f
            rel = s.relative_to(src)
            d = PKG / rel
            if not d.exists() or not filecmp.cmp(s, d, shallow=False):
                changes.append((s, d, rel, d.exists()))
    legacy_helper = PKG / LEGACY_HELPER
    # A loose-file overlay would leave the old helper in place, where pdfmd
    # would read it before the helper blocks in the incoming kit.
    remove_helper = ((src / KIT).is_file() and not (src / LEGACY_HELPER).exists()
                     and legacy_helper.is_file())
    print(f"  {len(changes)} package file(s) differ "
          f"({sum(1 for c in changes if not c[3])} new)")
    for _, _, rel, existed in changes[:40]:
        print(f"      {'~' if existed else '+'} {rel}")
    if len(changes) > 40:
        print(f"      ... and {len(changes) - 40} more")
    if remove_helper:
        print(f"      - {LEGACY_HELPER} (moved into {KIT})")
    for name in LIB_PATHS:
        if (src / name).exists() and (PKG / name).exists():
            sync_lib(PKG / name, src / name, a.apply, set(),
                     f"v{new_ver}", verbose=False)
    if ver and new_ver and vkey(ver) < vkey(new_ver):
        print()
        for l in changelog_digest(ver, new_ver, read_changelog(src))[:80]:
            print(f"    {l}")
    if not a.apply:
        print(f"\n  {D}Nothing was changed. Re-run with --apply.{O}")
        return 0
    bdir = PKG / BACKUP_DIR / f"package-{stamp()}"
    for s, d, rel, existed in changes:
        if existed:
            (bdir / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(d, bdir / rel)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
    if remove_helper:
        saved_helper = bdir / LEGACY_HELPER
        saved_helper.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(legacy_helper, saved_helper)
        legacy_helper.unlink()
    ok(f"package files updated; replaced files saved under {bdir}"
       if remove_helper or any(c[3] for c in changes) else "package files updated")
    ok(f"now at v{package_version()}")
    info("next: python3 scripts/update.py sync <your report folders> [--apply]")
    return 0


def main():
    ap = argparse.ArgumentParser(
        prog="update.py", description=__doc__.split("\n\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Every command is a dry run unless you add --apply.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status", help="installed version, LaTeX path, news")
    s.set_defaults(fn=cmd_status)
    p = sub.add_parser("pull", help="update the package itself")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--from", dest="from_dir", metavar="DIR",
                   help="an unzipped release folder instead of git")
    p.set_defaults(fn=cmd_pull)
    y = sub.add_parser("sync", help="merge release compounds/sources into "
                       "your own chemicals.tex / nulab.bib copies")
    y.add_argument("paths", nargs="*", help="folders (searched recursively) "
                   "or files; default: the current folder")
    y.add_argument("--apply", action="store_true")
    y.add_argument("--take", metavar="ID[,ID]",
                   help="for entries that differ, use the release's version")
    y.add_argument("--fix-lua", action="store_true",
                   help="replace a copied nulabreport.lua by a symlink")
    y.add_argument("--brief", action="store_true",
                   help="don't print the diff of differing entries")
    y.set_defaults(fn=cmd_sync)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
