#!/usr/bin/env python3
"""smoke-hash.py -- has anything the smoke test reads changed since it last passed?

smoke-test.sh calls this at its start and its end; it is not meant to be run by hand,
except `explain`:

    smoke-hash.py snapshot  OUT.json             hash everything the test reads, write it
    smoke-hash.py check     SNAP.json LEVEL      exit 0 = nothing changed since a pass that
                                                 covers LEVEL (quick|full): skip the run;
                                                 exit 1 = run (prints what changed)
    smoke-hash.py record    SNAP.json LEVEL      the run passed: remember SNAP (a full pass
                                                 also counts as a quick one)
    smoke-hash.py explain                        what changed since the last pass, per file
    smoke-hash.py section-check SNAP NAME        the same for one of the three slow sections
    smoke-hash.py section-record SNAP NAME       (parts, templates, plotcache): it passed

What is hashed (v1.28.10): the package files in the repository's root, dependencies/,
examples/, templates/, tools/, scripts/ and office/, minus built *.pdf and the rebuild caches;
pdfmd.py (the file behind `pdfmd`, found as the test finds it); irspec's source when
~/dev/py/irspec exists (the "IR tools forwarding" and "irspec excerpt" checks read it);
and the versions of pandoc, lualatex and python3. In a .sty/.tex/.cls file a line that is
only a `%` comment is dropped before hashing: it cannot change what TeX does, so a comment
edit does not rerun a 10-minute test. Nothing else is normalised (a `#` line in a .py or
.sh file can sit inside a docstring or a heredoc, and those are data).

The stamps live in the temporary directory, keyed by checkout: the snapshot of the last
quick pass and of the last full pass. The snapshot is taken when the test STARTS, so an
edit made while it runs is not blessed by it.

Per section (v1.28.10): the three slow sections of the full run (split-file reports, templates
and snippets, plot cache) are self-contained, so each has its own stamp, over the core package
files (nulabreport.sty/.lua, the CSL, chemicals.tex, nulab.bib, the metadata and preamble files,
assets/, pdfmd, the tool versions), the paths it reads (SECTIONS below), its function in
smoke-test.sh and the harness text above the slow sections. Edit templates/ and only the
templates section reruns; edit nulabreport.sty and all three do. A section is recorded only
when it ran, passed at least one check and failed none (a "skip (needs ...)" is not a pass).
The fast sections run in order and feed each other, so they are not split further.

Limits: it cannot see what is outside that list (an installed font, a TeX Live update);
`smoke-test.sh --force` runs regardless.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = os.environ.get("SMOKE_HASH_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_FILES = re.compile(r"^(nulabreport\.(sty|lua|kit)|(?:nu-labreport|ieee)\.csl|nulabreport-pdfmd\.yaml|chemicals\.tex|nulab\.bib|"
                        r"[\w-]*metadata\.yaml|preamble\.tex)$")
TOP_DIRS = ("assets", "dependencies", "examples", "scripts", "templates", "tools", "office")
CORE = re.compile(r"^(nulabreport\.(sty|lua|kit)|(?:nu-labreport|ieee)\.csl|nulabreport-pdfmd\.yaml|chemicals\.tex|nulab\.bib|"
                  r"[\w-]*metadata\.yaml|preamble\.tex|assets/.*)$")
# what each slow section reads besides the core files (prefixes of repository-relative paths)
SECTIONS = {
    "parts": {"func": "section_parts", "paths": ("examples/tex/split-report-demo/", "examples/tex/tex/")},
    "templates": {"func": "section_templates", "paths": ("templates/",)},
    "plotcache": {"func": "section_plotcache", "paths": (
        "templates/new-report.sh", "templates/CHEM212L/", "templates/snippets/",
        "dependencies/plot_cache_check.py", "examples/tex/ch1_plain.csv", "examples/tex/resgent_plain.csv",
        "examples/tex/gc/", "examples/tex/titration_demo.csv")},
}
HARNESS_END = "# ---- the three slow sections"
SKIP_PARTS = ("__pycache__", ".smoke-stamps", "nulab-backups", ".DS_Store")
SKIP_SUFFIX = (".pdf", ".pyc", ".aux", ".log", ".fdb_latexmk", ".fls", ".synctex.gz")
TEX_SUFFIX = (".sty", ".tex", ".cls")
COMMENT_LINE = re.compile(rb"^[ \t]*%.*$")
LEVELS = ("quick", "full")


def listing(root):
    """Repository-relative paths the test may read (tracked or not yet tracked)."""
    try:
        out = subprocess.run(["git", "-C", root, "ls-files", "-co", "--exclude-standard"],
                             capture_output=True, text=True, check=True).stdout.split("\n")
        files = [p for p in out if p]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for d, dirs, names in os.walk(root):
            dirs[:] = [x for x in dirs if x not in (".git", "_superseded") or d != root]
            files += [os.path.relpath(os.path.join(d, n), root) for n in names]
    keep = []
    for p in files:
        top = p.split("/", 1)[0]
        if "/" not in p:
            ok = bool(ROOT_FILES.match(p))
        else:
            ok = top in TOP_DIRS
        if ok and not any(s in p for s in SKIP_PARTS) \
                and (not p.endswith(SKIP_SUFFIX) or p.startswith("assets/")) \
                and os.path.isfile(os.path.join(root, p)):
            keep.append(p)
    return sorted(keep)


def digest(path, normalise_tex):
    with open(path, "rb") as f:
        data = f.read()
    if normalise_tex:
        data = b"\n".join(l for l in data.split(b"\n") if not COMMENT_LINE.match(l))
    return hashlib.sha256(data).hexdigest()


def tool_version(cmd):
    exe = shutil.which(cmd[0])
    if not exe:
        return "absent"
    r = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True)
    return ((r.stdout or r.stderr).strip().splitlines() or ["?"])[0]


def pdfmd_files():
    """Fingerprint the command the harness selects and its Python source.

    Verbose Python imports identify the implementation even through a launcher
    or a virtual environment. If it cannot be identified, do not reuse a pass.
    """
    selected = os.environ.get("SMOKE_PDFMD") or shutil.which("pdfmd")
    fallback = os.path.expanduser("~/dev/python-projects/pdfmd.py")
    if not selected and os.path.isfile(fallback):
        selected = fallback
    if not selected:
        return {"<pdfmd>": "absent"}
    selected = os.path.realpath(selected)
    files = {"<pdfmd launcher>": hashlib.sha256(
        (selected + digest(selected, False)).encode()).hexdigest()}
    command = [sys.executable, selected] if selected == os.path.realpath(fallback) else [selected]
    try:
        run = subprocess.run([*command, "--version"], capture_output=True, text=True,
                             errors="replace", env={**os.environ, "PYTHONVERBOSE": "1"})
    except OSError:
        run = None
    sources = set()
    if selected.endswith(".py"):
        sources.add(selected)
    if run:
        for line in run.stderr.splitlines():
            m = re.match(r"# .* matches (.*pdfmd[^/\\]*\.py)$", line)
            if m and os.path.isfile(m.group(1)):
                sources.add(m.group(1))
            m = re.match(r"# code object from ['\"]?(.*pdfmd.*?\.pyc?)['\"]?$", line)
            if m:
                path = m.group(1)
                if path.endswith(".pyc"):
                    try:
                        path = importlib.util.source_from_cache(path)
                    except ValueError:
                        path = path[:-1]
                if os.path.isfile(path):
                    sources.add(path)
        files["<pdfmd version>"] = hashlib.sha256(run.stdout.encode()).hexdigest()
    for path in sorted(sources):
        files["<pdfmd source>/" + os.path.realpath(path)] = digest(path, False)
    if not sources:
        files["<pdfmd unresolved>"] = str(time.time_ns())
    return files


def snapshot(root=HERE):
    files = {p: digest(os.path.join(root, p), p.endswith(TEX_SUFFIX)) for p in listing(root)}
    files.update(pdfmd_files())
    irspec = os.path.expanduser("~/dev/py/irspec/src")
    if os.path.isdir(irspec):
        for d, dirs, names in os.walk(irspec):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for n in names:
                if n.endswith((".py", ".sty", ".R")):
                    full = os.path.join(d, n)
                    files["<irspec>/" + os.path.relpath(full, irspec)] = digest(full, n.endswith(".sty"))
    files["<pandoc>"] = hashlib.sha256(tool_version(["pandoc", "--version"]).encode()).hexdigest()
    files["<lualatex>"] = hashlib.sha256(tool_version(["lualatex", "--version"]).encode()).hexdigest()
    files["<python3>"] = hashlib.sha256(tool_version(["python3", "--version"]).encode()).hexdigest()
    total = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    return {"hash": total, "files": files, "sections": section_hashes(files, root),
            "date": time.strftime("%Y-%m-%d %H:%M:%S")}


def function_text(script, name):
    """The body of `name() { ... }` in smoke-test.sh (up to the first line that is just `}`)."""
    m = re.search(rf"^{name}\(\) \{{\n.*?^\}}\n", script, re.M | re.S)
    return m.group(0) if m else ""


def section_hashes(files, root):
    """A hash per slow section: core files + its own paths + its function + the harness text."""
    try:
        with open(os.path.join(root, "dependencies", "smoke-test.sh"), encoding="utf-8") as f:
            script = f.read()
    except OSError:
        return {}
    harness = script.split(HARNESS_END)[0]
    shared = {k: v for k, v in files.items() if CORE.match(k) or k.startswith("<")}
    out = {}
    for name, spec in SECTIONS.items():
        own = {k: v for k, v in files.items() if k.startswith(spec["paths"])}
        blob = json.dumps([shared, own, function_text(script, spec["func"]), harness], sort_keys=True)
        out[name] = hashlib.sha256(blob.encode()).hexdigest()
    return out


def stamp_path():
    root = Path(HERE).resolve()
    temp = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve()
    if root in (temp, *temp.parents):
        raise ValueError("TMPDIR must be outside the checkout")
    key = hashlib.sha256(os.fsencode(root)).hexdigest()
    return temp / f"nulabreport-smoke-{key}.json"


def load_stamps(path):
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def changed(old, new):
    o, n = old.get("files", {}), new.get("files", {})
    out = [f"{p} (changed)" for p in sorted(o.keys() & n.keys()) if o[p] != n[p]]
    out += [f"{p} (new)" for p in sorted(n.keys() - o.keys())]
    out += [f"{p} (gone)" for p in sorted(o.keys() - n.keys())]
    return out


def covering(stamps, level):
    """The stamps whose pass covers `level`: a full pass covers a quick run too."""
    return [stamps[l] for l in (("quick", "full") if level == "quick" else ("full",)) if l in stamps]


def main(argv):
    if not argv or argv[0] not in ("snapshot", "check", "record", "explain", "section-check",
                                   "section-record"):
        sys.exit(__doc__)
    cmd = argv[0]
    if cmd == "snapshot":
        with open(argv[1], "w", encoding="utf-8") as f:
            json.dump(snapshot(), f)
        return 0
    path = stamp_path()
    stamps = load_stamps(path)
    if cmd == "explain":
        now = snapshot()
        for level in LEVELS:
            if level not in stamps:
                print(f"{level}: no pass recorded")
                continue
            diff = changed(stamps[level], now)
            print(f"{level}: last pass {stamps[level]['date']}; "
                  + ("nothing changed" if not diff else f"{len(diff)} changed:"))
            for d in diff[:40]:
                print("   ", d)
        return 0
    with open(argv[1], encoding="utf-8") as f:
        snap = json.load(f)
    if cmd.startswith("section-"):
        name = argv[2]
        if name not in SECTIONS:
            sys.exit(f"section must be one of {tuple(SECTIONS)}")
        mine = snap.get("sections", {}).get(name)
        known = stamps.get("sections", {}).get(name)
        if cmd == "section-record":
            stamps.setdefault("sections", {})[name] = {"hash": mine, "date": snap["date"]}
            with path.open("w", encoding="utf-8") as f:
                json.dump(stamps, f)
            return 0
        if mine and known and known["hash"] == mine:
            print(f"unchanged since its pass of {known['date']} (the core files, its own inputs and its code "
                  "are the same): not run. --force runs it.")
            return 0
        return 1
    level = argv[2]
    if level not in LEVELS:
        sys.exit(f"level must be one of {LEVELS}")
    if cmd == "record":
        for l in (LEVELS if level == "full" else ("quick",)):
            stamps[l] = snap
        with path.open("w", encoding="utf-8") as f:
            json.dump(stamps, f)
        return 0
    # check
    for s in covering(stamps, level):
        if s["hash"] == snap["hash"]:
            print(f"Nothing the smoke test reads has changed since the {level} pass of {s['date']} "
                  "(comment-only lines in .sty/.tex files do not count): not running it. "
                  "--force runs it anyway.")
            return 0
    cov = covering(stamps, level)
    if not cov:
        print(f"No earlier {level} pass on record: running everything.")
    else:
        diff = changed(cov[-1], snap)
        print(f"Changed since the last pass ({cov[-1]['date']}): "
              + ", ".join(diff[:8]) + (f" ... and {len(diff) - 8} more" if len(diff) > 8 else ""))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
