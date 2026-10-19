#!/usr/bin/env python3
"""sds -- look things up in the downloaded Safety Data Sheets without opening them.

Works on every *.pdf in this folder (vendor SDSs, so far all Fisher /
Thermo Fisher / Acros, 16-section OSHA HazCom layout). Text comes from
`pdftotext -layout` (poppler) on the fly; nothing is cached.

Commands (PATTERN is a case-insensitive Python regex; SDS is a file name,
a CAS number, or any regex matching one product name):
  sds index                 rebuild sds_index.tsv (file, product, CAS,
                            catalogue numbers, revision, bib key) and print it
  sds props SDS             the values chemicals.tex uses: flash point,
                            mp, bp, density, water solubility, OSHA
                            classification, NFPA ratings, MW
  sds section SDS N         one whole numbered section (e.g. 9)
  sds find PATTERN          every matching line in every SDS, with its section

The bib key is found in ../../nulab.bib (nulabreport's own): an
@misc{sds-...} entry that names this file ("Downloaded locally as FILE") or
whose url partNumber is one of the SDS's catalogue numbers.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIB = HERE.parent.parent / "nulab.bib"
INDEX = HERE / "sds_index.tsv"
SECTION = re.compile(r"^\s*(\d{1,2})\.\s+[A-Z]")
FOOTER = re.compile(r"^_{20,}$|^\s*Page \d+ / \d+\s*$|Revision Date \d")

PROPS = [
    ("flash point", r"^\s*Flash Point\b"),
    ("melting point", r"^\s*Melting Point"),
    ("boiling point", r"^\s*Boiling Point"),
    ("density", r"^\s*(Density|Specific Gravity)"),
    ("water solubility", r"^\s*(Water )?Solubility\b"),
    ("molecular weight", r"^\s*Molecular Weight"),
]


def text(pdf: Path) -> list[str]:
    try:
        out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                             capture_output=True, text=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("pdftotext not found (brew install poppler)")
    return [l.rstrip() for l in out.splitlines()]


def sections(lines: list[str]) -> dict[int, list[str]]:
    """{section number: lines}, page headers/footers dropped. Section 0 is
    whatever precedes '1. Identification'."""
    out, cur = {0: []}, 0
    for l in lines:
        if FOOTER.search(l.strip()) or not l.strip():
            continue
        m = SECTION.match(l)
        if m and int(m.group(1)) == cur + 1:
            cur = int(m.group(1))
            out[cur] = []
        out[cur].append(l)
    return out


def field(lines: list[str], label: str) -> str:
    for l in lines:
        m = re.match(rf"^\s*{label}\s*:?\s{{2,}}(.+)$", l)
        if m:
            return re.sub(r"\s{2,}", " ", m.group(1)).strip()
    return ""


def meta(pdf: Path) -> dict:
    lines = text(pdf)
    head = " ".join(lines[:6])
    rev = re.search(r"Revision Date\s+(\S+)", head)
    num = re.search(r"Revision Number\s+(\d+)", head)
    cats = field(lines, r"Cat No\. ?")
    return {
        "file": pdf.name,
        "product": field(lines, "Product Name"),
        "cas": field(lines, "CAS No"),
        "cat": ";".join(c.strip() for c in cats.split(";") if c.strip()),
        "revision": f"{rev.group(1) if rev else '?'} (no. {num.group(1) if num else '?'})",
        "lines": lines,
    }


def bib_key(m: dict) -> str:
    if not BIB.exists():
        return "?"
    for entry in re.split(r"\n(?=@)", BIB.read_text(errors="replace")):
        k = re.match(r"@\w+\{(sds-[^,]+),", entry)
        if not k:
            continue
        if m["file"] in entry:
            return k.group(1)
        pn = re.search(r"partNumber=([A-Z0-9]+)", entry)
        if pn and pn.group(1) in m["cat"].split(";"):
            return k.group(1)
    return "(none)"


def resolve(spec: str) -> Path:
    pdfs = sorted(HERE.glob("*.pdf"))
    exact = [p for p in pdfs if p.name == spec or p.stem == spec]
    if exact:
        return exact[0]
    hits = [p for p in pdfs
            if re.search(spec, (lambda m: f"{m['product']} {m['cas']} {m['cat']} {p.name}")(meta(p)), re.I)]
    if len(hits) != 1:
        sys.exit(f"'{spec}' matches {len(hits)} SDSs: {[p.name for p in hits]}")
    return hits[0]


def cmd_index(_):
    rows = []
    for pdf in sorted(HERE.glob("*.pdf")):
        m = meta(pdf)
        rows.append([m["file"], m["product"], m["cas"], m["cat"], m["revision"], bib_key(m)])
    INDEX.write_text("file\tproduct\tcas\tcatalogue\trevision\tbib\n"
                     + "".join("\t".join(r) + "\n" for r in rows))
    w = [max(len(r[i]) for r in rows) for i in range(6)]
    for r in rows:
        print("  ".join(c.ljust(w[i]) for i, c in enumerate(r)).rstrip())
    print(f"-> {INDEX.name} ({len(rows)} SDSs)")


def cmd_props(a):
    pdf = resolve(a.sds)
    m = meta(pdf)
    sec = sections(m["lines"])
    print(f"{m['file']}: {m['product']}, CAS {m['cas']}, rev. {m['revision']}, bib {bib_key(m)}")
    s9 = sec.get(9, [])
    for name, pat in PROPS:
        vals = [re.sub(r"\s{2,}", "  ", l.strip()) for l in s9 if re.search(pat, l, re.I)]
        print(f"  {name:17s} " + (" | ".join(vals) if vals else "(not in section 9)"))
    s2 = " ".join(l.strip() for l in sec.get(2, []))
    osha = re.search(r"(This (?:chemical|product) is (?:not )?considered hazardous.*?\)\.?)", s2)
    print(f"  {'classification':17s} " + (osha.group(1) if osha else "see section 2 (sds section ... 2)"))
    s5 = sec.get(5, [])
    for i, l in enumerate(s5):
        if re.match(r"^\s*Health\s+Flammability", l) and i + 1 < len(s5):
            print(f"  {'NFPA (H/F/I)':17s} " + " / ".join(s5[i + 1].split()[:3]))


def cmd_section(a):
    pdf = resolve(a.sds)
    sec = sections(text(pdf))
    if a.n not in sec:
        sys.exit(f"{pdf.name} has no section {a.n}")
    print("\n".join(sec[a.n]))


def cmd_find(a):
    rx = re.compile(a.pattern, re.I)
    for pdf in sorted(HERE.glob("*.pdf")):
        for n, lines in sections(text(pdf)).items():
            for l in lines:
                if rx.search(l):
                    print(f"{pdf.name} s{n}: {re.sub(r'\s{2,}', '  ', l.strip())}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("index").set_defaults(f=cmd_index)
    p = sub.add_parser("props"); p.add_argument("sds"); p.set_defaults(f=cmd_props)
    p = sub.add_parser("section"); p.add_argument("sds"); p.add_argument("n", type=int); p.set_defaults(f=cmd_section)
    p = sub.add_parser("find"); p.add_argument("pattern"); p.set_defaults(f=cmd_find)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
