#!/usr/bin/env python3
"""crc -- look things up in the CRC Handbook (97th ed.) without scrolling it.

Works off two files next to this script's parent folder:
  ../CRC_Handbook_of_Chemistry_and_Physics_97.pdf   (the book)
  crc97.txt   (its text layer, one "--- Page N (label) ---" marker per page),
              rebuilt with:  batchocr ../CRC_Handbook_of_Chemistry_and_Physics_97.pdf -o crc97.txt

Commands (PATTERN is a case-insensitive Python regex):
  crc find PATTERN [-s 3]     every matching line, with printed page + PDF page
  crc row PATTERN [-s 3]      rebuild matching table rows from the PDF itself,
                              with superscripts restored (1.636^25 = at 25 degC)
                              and the column headers of that page
  crc page LABEL              print one page's text by printed label (e.g. 3-462)
  crc toc [PATTERN]           search the book's own table of contents

-s/--section limits hits to printed pages "<section>-...", e.g. -s 4 for
Section 4 (inorganic compounds), -s 15 for practical lab data.
"""

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "CRC_Handbook_of_Chemistry_and_Physics_97.pdf"
TXT = HERE / "crc97.txt"
TOC_PAGES = range(12, 20)  # physical pages of the printed Table of Contents
MARKER = re.compile(r"^--- Page (\d+)(?: \((.+)\))? ---$")


def load_pages() -> list[tuple[int, str, list[str]]]:
    """[(physical page, printed label, lines)] from crc97.txt."""
    if not TXT.exists():
        sys.exit(f"{TXT} missing -- rebuild it with:\n"
                 f"  batchocr '{PDF}' -o '{TXT}'")
    pages, cur = [], None
    for line in TXT.read_text(errors="replace").splitlines():
        m = MARKER.match(line)
        if m:
            cur = (int(m.group(1)), m.group(2) or m.group(1), [])
            pages.append(cur)
        elif cur:
            cur[2].append(line)
    return pages


def in_section(label: str, section: str | None) -> bool:
    return section is None or label.startswith(f"{section}-")


def cmd_find(args):
    rx = re.compile(args.pattern, re.I)
    n = 0
    for pno, label, lines in load_pages():
        if not in_section(label, args.section):
            continue
        for line in lines:
            if rx.search(line):
                print(f"p. {label:>7} (pdf {pno:>4}) | {line.strip()}")
                n += 1
    if not n:
        print("no matches", file=sys.stderr)


def page_header(lines: list[str]) -> list[str]:
    """Running head + column-header lines at the top of a table page: every
    non-blank line before the first one that starts with an entry number."""
    out = []
    for line in lines:
        if re.match(r"^\s*\d+\s+\S", line) and out:
            break
        if line.strip():
            out.append(line.rstrip())
    return out[:8]


def span_text(s, baseline, small) -> str:
    t = s["text"].strip()
    return f"^{t}" if s["flags"] & 1 or (small(s) and s["origin"][1] < baseline - 0.5) else t


def join_spans(spans, baseline, small) -> str:
    """Join one visual line's spans: sub/superscripts glue to the previous
    span, a real horizontal gap becomes a space."""
    out, last_x1, last_small = "", None, False
    for s in sorted(spans, key=lambda s: s["bbox"][0]):
        t = span_text(s, baseline, small)
        gap = s["bbox"][0] - last_x1 if out else 0
        if out and not small(s) and gap > (2 if last_small else 1):
            out += " "
        out += t
        last_x1, last_small = s["bbox"][2], small(s)
    return out


def pdf_rows(page, rx):
    """Rebuild the table rows of a PDF page from its text spans and yield
    the ones matching rx (plus their wrapped continuation lines), each as a
    list of (column header, value). Superscripts become ^N (1.636^25 =
    measured at 25 degC); subscripts stay inline (C8H5KO4). Header is None
    when the page has no bold column-header row to align against."""
    spans = [s for b in page.get_text("dict")["blocks"]
             for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]
    sizes = [round(s["size"], 1) for s in spans]
    body = max(set(sizes), key=sizes.count, default=0)  # most common = table text
    small = lambda s: s["size"] < body * 0.8
    # Baselines come from full-size text; small (sub/superscript) spans are
    # attached to the nearest baseline.
    baselines = []
    for s in sorted((s for s in spans if not small(s)), key=lambda s: s["origin"][1]):
        y = s["origin"][1]
        if not baselines or y - baselines[-1] > 1.0:
            baselines.append(y)
    rows = {y: [] for y in baselines}
    for s in spans:
        y = s["origin"][1]
        near = min(baselines, key=lambda b: abs(b - y), default=None)
        if near is not None and abs(near - y) < 4:
            rows[near].append(s)

    # Column headers: bold, not the (larger) running head, above the first
    # row that starts with an entry number. A header word that overlaps an
    # existing column horizontally ("Wt." under "Mol.") joins it; a sub/
    # superscript or a word butting up against the previous one ("g cm" +
    # "-3", "n" + "D") is appended to it.
    first_entry = next((y for y in baselines
                        if re.match(r"\d+$", min(rows[y], key=lambda s: s["bbox"][0])["text"].strip())),
                       None)
    columns = []  # [x0, x1, label]
    overlap = lambda a0, a1, b0, b1: min(a1, b1) - max(a0, b0)
    if first_entry is not None:
        for y in baselines:
            if y >= first_entry:
                break
            if y < first_entry - 25:  # titles/bylines well above the header band
                continue
            placed_this_row = []
            for s in sorted(rows[y], key=lambda s: s["bbox"][0]):
                if not s["flags"] & 16 or s["size"] > body * 1.3:
                    continue
                x0, x1 = s["bbox"][0], s["bbox"][2]
                t = span_text(s, y, small)
                prev = placed_this_row[-1] if placed_this_row else None
                if prev and (small(s) or x0 - prev[1] < 2.5):
                    prev[2] += t if small(s) else " " + t
                    prev[1] = max(prev[1], x1)
                    continue
                col = next((c for c in columns if c not in placed_this_row
                            and overlap(c[0], c[1], x0, x1) > 0), None)
                if col:
                    col[2] += " " + t
                    col[0], col[1] = min(col[0], x0), max(col[1], x1)
                else:
                    col = [x0, x1, t]
                    columns.append(col)
                placed_this_row.append(col)
        columns.sort()

    def column_of(s):
        """Header most overlapping the value, else the nearest header centre
        (Section 4 centres its headers over wider value columns)."""
        if not columns:
            return None
        x0, x1 = s["bbox"][0], s["bbox"][2]
        best = max(columns, key=lambda c: overlap(c[0], c[1], x0, x1))
        if overlap(best[0], best[1], x0, x1) <= 0:
            best = min(columns, key=lambda c: abs((c[0] + c[1]) / 2 - (x0 + x1) / 2))
        return best[2].strip()

    lefts = {y: min(s["bbox"][0] for s in rows[y]) for y in baselines}
    for i, y in enumerate(baselines):
        if not rx.search(join_spans(rows[y], y, small)):
            continue
        block = [y]
        for ny in baselines[i + 1:i + 5]:
            if lefts[ny] <= lefts[y] + 5:  # next entry starts back at the left edge
                break
            block.append(ny)
        if not columns:
            yield [(None, join_spans(rows[b], b, small)) for b in block]
            continue
        cells = {}
        for b in block:
            by_col = {}
            for s in rows[b]:
                by_col.setdefault(column_of(s), []).append(s)
            for col, ss in by_col.items():
                cells.setdefault(col, []).append(join_spans(ss, b, small))
        order = [c[2].strip() for c in columns]
        yield [(c, " ".join(cells[c])) for c in sorted(cells, key=lambda c: order.index(c) if c in order else -1)]


def cmd_row(args):
    import pymupdf
    rx = re.compile(args.pattern, re.I)
    doc = pymupdf.open(PDF)
    hits = [(pno, label, lines) for pno, label, lines in load_pages()
            if in_section(label, args.section) and any(rx.search(l) for l in lines)]
    if not hits:
        sys.exit("no matches")
    for pno, label, lines in hits[:args.max]:
        print(f"==== p. {label} (pdf {pno}) ====")
        head = page_header(lines)
        if head:
            print("  " + re.sub(r"\s{2,}", "  ", head[0].strip()))
        found = False
        for n, cells in enumerate(pdf_rows(doc[pno - 1], rx)):
            found = True
            if n == args.max_rows:
                print("  (more rows match on this page; tighten the pattern)\n")
                break
            if cells[0][0] is None:
                if n == 0:  # no column labels found: show the page's own header lines
                    print("\n".join("  " + h.strip() for h in head[1:]))
                print("\n".join("  " + v for _, v in cells))
            else:
                w = max(len(c or "?") for c, _ in cells)
                print("\n".join(f"  {c or '?':<{w}}  {v}" for c, v in cells))
            print()
        if not found:  # pattern spans a PDF line break; show the text-layer line
            for l in lines:
                if rx.search(l):
                    print("  " + l.strip())
        print()
    if len(hits) > args.max:
        print(f"({len(hits) - args.max} more pages match; raise --max or add -s)",
              file=sys.stderr)


def cmd_page(args):
    for pno, label, lines in load_pages():
        if label == args.label or str(pno) == args.label:
            print(f"==== p. {label} (pdf {pno}) ====")
            print("\n".join(lines))
            return
    sys.exit(f"no page labelled {args.label!r}")


def cmd_toc(args):
    rx = re.compile(args.pattern or ".", re.I)
    for pno, label, lines in load_pages():
        if pno in TOC_PAGES:
            for line in lines:
                if line.strip() and rx.search(line):
                    print(line.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in [("find", cmd_find), ("row", cmd_row)]:
        p = sub.add_parser(name)
        p.add_argument("pattern")
        p.add_argument("-s", "--section")
        p.set_defaults(fn=fn)
        if name == "row":
            p.add_argument("--max", type=int, default=5, help="pages to show (default 5)")
            p.add_argument("--max-rows", type=int, default=4, help="rows per page (default 4)")
    p = sub.add_parser("page"); p.add_argument("label"); p.set_defaults(fn=cmd_page)
    p = sub.add_parser("toc"); p.add_argument("pattern", nargs="?"); p.set_defaults(fn=cmd_toc)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
