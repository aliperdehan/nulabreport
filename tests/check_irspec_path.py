"""Check that an isolated TeX build resolves and loads the selected irspec style."""
import argparse
from pathlib import Path
import subprocess


STYLE = "irspec.sty"


def recorded_styles(record, name):
    cwd = record.parent
    paths = set()
    for line in record.read_text(errors="replace").splitlines():
        if line.startswith("PWD "):
            cwd = Path(line[4:])
        elif line.startswith("INPUT ") and Path(line[6:]).name == name:
            paths.add((cwd / line[6:]).resolve())
    return paths


def check_lookup(expected, *, cwd=None, env=None):
    result = subprocess.run(
        ["kpsewhich", STYLE], cwd=cwd, env=env, capture_output=True, text=True, check=False,
    )
    found = result.stdout.strip()
    if result.returncode or not found or Path(found).resolve() != expected.resolve(strict=True):
        raise ValueError(f"kpsewhich {STYLE}: expected {expected}, found {found or 'nothing'}")
    return expected.resolve(strict=True)


def check_recorder(record, expected):
    paths = recorded_styles(record, STYLE)
    required = {expected.resolve(strict=True)} if expected is not None else set()
    if paths != required:
        found = ", ".join(map(str, sorted(paths))) or "nothing"
        raise ValueError(f"{record}: expected {expected or 'no irspec load'}, found {found}")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen_tex", type=Path, help="directory containing the selected irspec.sty")
    parser.add_argument("recorders", nargs="*", type=Path, help="TeX recorder files to check")
    parser.add_argument("--search-only", action="store_true", help="expect no irspec load in recorders")
    args = parser.parse_args()
    if not args.search_only and not args.recorders:
        parser.error("supply at least one recorder or use --search-only")
    try:
        expected = check_lookup(args.frozen_tex / STYLE)
        for record in args.recorders:
            check_recorder(record, None if args.search_only else expected)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(expected)


if __name__ == "__main__":
    main()
