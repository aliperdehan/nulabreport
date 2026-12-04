#!/usr/bin/env python3
"""Fetch PubChem PUG-View records into this folder.

  fetch.py CID [CID ...]      new records, saved in the root as COMPOUND_CID_<cid>.json
                              (a REFCHEM id is written RefChem:<id>); then follow the
                              workflow in CLAUDE.md
  fetch.py --restore          every CID listed in chemicals_index.tsv that has no JSON in
                              root or parsed/ yet, saved in parsed/ (rebuilds the cache on
                              a new machine, since the JSONs are not in git)
  fetch.py --restore --dry-run    list what would be fetched, fetch nothing

A restored record is PubChem's current version, so its Modify Date can be newer than
the one chemicals.tex was read from. Re-check a value before changing an entry.
Uses curl (the method in CLAUDE.md), retries a busy server, and waits between records.
"""

import argparse
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEX = HERE / "chemicals_index.tsv"
BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data"
PAUSE = 0.5  # seconds; PubChem asks for no more than about 5 requests/s


def target(cid: str):
    """(file name, url) for a CID or a RefChem:<id>."""
    if cid.startswith("RefChem:"):
        n = cid.split(":", 1)[1]
        base, kind, ident = f"REFCHEM_RefChemID_{n}", "refchem", n
    else:
        base, kind, ident = f"COMPOUND_CID_{cid}", "compound", cid
    url = f"{BASE}/{kind}/{ident}/JSON/?response_type=save&response_basename={base}"
    return f"{base}.json", url


def fetch(cid: str, dest: Path) -> bool:
    name, url = target(cid)
    out = dest / name
    tmp = dest / (name + ".part")
    r = subprocess.run(
        ["curl", "-sS", "--fail", "--retry", "5", "--retry-delay", "3",
         "--retry-all-errors", "-o", str(tmp), url])
    if r.returncode:
        tmp.unlink(missing_ok=True)
        print(f"{cid}: curl failed ({r.returncode})", file=sys.stderr)
        return False
    try:
        rec = json.loads(tmp.read_text())["Record"]
        assert rec["Section"]
    except (ValueError, KeyError, AssertionError):
        tmp.unlink(missing_ok=True)
        print(f"{cid}: not a complete PUG-View record", file=sys.stderr)
        return False
    tmp.rename(out)
    print(f"{cid}: {rec.get('RecordTitle', '?')} -> {out.relative_to(HERE)}")
    return True


def have(cid: str) -> bool:
    name, _ = target(cid)
    return (HERE / name).exists() or (HERE / "parsed" / name).exists()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cids", nargs="*")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if bool(a.cids) == a.restore:
        ap.error("give CIDs, or --restore")

    if a.restore:
        with INDEX.open() as f:
            todo = [row["cid"] for row in csv.DictReader(f, delimiter="\t")]
        todo = [c for c in todo if not have(c)]
        dest = HERE / "parsed"
    else:
        todo, dest = [c for c in a.cids if not have(c)], HERE
        for c in a.cids:
            if have(c):
                print(f"{c}: already here, skipped")
    print(f"{len(todo)} to fetch")
    if a.dry_run:
        print(" ".join(todo))
        return
    dest.mkdir(exist_ok=True)
    failed = []
    for c in todo:
        if not fetch(c, dest):
            failed.append(c)
        time.sleep(PAUSE)
    if failed:
        sys.exit(f"failed: {' '.join(failed)}")


if __name__ == "__main__":
    main()
