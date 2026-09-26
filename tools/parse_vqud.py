#!/usr/bin/env python3
"""
parse_vqud.py -- Extract UV-Vis quantitation data from Shimadzu UVProbe/LabSolutions
.vqud files into clean CSV.

USAGE:
    python3 parse_vqud.py <input.vqud> <output_prefix>

Produces, for whichever tables actually contain data in the file:
    <output_prefix>_standard_full.csv      one row per replicate + average (calibration curve)
    <output_prefix>_standard_summary.csv   one row per group (averages only) + a Block column
                                            separating distinct calibration-curve runs
    <output_prefix>_sample_full.csv        unknown-sample readings
    <output_prefix>_sample_summary.csv     one row per unknown-sample group

Background: .vqud is a Compound File Binary (OLE2/CFB) container -- the same
container format used by old .doc/.xls files. Inside, each logical table
("Standard Table", "Sample Table") is a folder of streams. Two kinds of
streams matter:

  <Table>/Column Data/<ColumnName>
      A flat, length-prefixed ASCII value list:
          [6-byte header][1-byte length][value bytes][1-byte length][value bytes]...
      IMPORTANT: different columns can have different numbers of entries
      (e.g. 'Conc' and 'Result' are frequently shorter than 'RowID' because
      not every row re-stores every field). Do NOT assume two Column Data
      streams line up positionally unless you've checked they're the same
      length. 'RowID' and 'WL540.0 Modified' (Standard Table) / 'WL540.0'
      (Sample Table) were verified to be the same length and in the same
      physical row order, so they zip safely by position. This was checked
      against all 47 groups' printed averages in the source PDF with zero
      mismatches.

  <Table>/Column Configuration/<ColumnName>
      A keyed structure: repeated records of
          [8-byte marker \x01\x00\x00\x00\x03\x00\x00\x00]
          [1-byte len][RowID bytes][1-byte len][Value bytes]
      This is a genuine RowID -> value dictionary (order-independent), used
      here for 'Sample Name' and 'Type'.

Row-ID convention: each measurement group of a triplicate is stored as four
rows sharing a base number N: "N" (rep 1), "N-2" (rep 2), "N-3" (rep 3),
"N-Avg" (the average LabSolutions reports). Concentration is not reliably
stored per-row for the Standard Table -- it's derived from the Sample Name
instead (numeric name = mg/L; 'Blank'/'B' = 0, except rows typed 'BLK-*'
which LabSolutions treats as excluded blanks with no assigned Conc, matching
the printed report). The Sample Table's 'Conc' stream (back-calculated from
the calibration curve) IS reliable and is used as-is.
"""
import csv
import sys

import olefile


def parse_stream(ole, path):
    try:
        data = ole.openstream(path).read()
    except OSError:
        return []
    body = data[6:]
    vals, i = [], 0
    while i < len(body):
        length = body[i]
        i += 1
        vals.append(body[i:i + length].decode('latin1'))
        i += length
    return vals


def parse_config(ole, path):
    try:
        data = ole.openstream(path).read()
    except OSError:
        return {}
    marker = b'\x01\x00\x00\x00\x03\x00\x00\x00'
    out, idx = {}, 0
    while True:
        pos = data.find(marker, idx)
        if pos == -1:
            break
        p = pos + len(marker)
        l1 = data[p]; p += 1
        rowid = data[p:p + l1].decode('latin1'); p += l1
        l2 = data[p]; p += 1
        val = data[p:p + l2].decode('latin1'); p += l2
        out[rowid] = val
        idx = p
    return out


def derive_conc(name, typ):
    if typ.startswith('BLK'):
        return ''
    if name in ('Blank', 'B'):
        return '0.000'
    try:
        return f'{float(name):.3f}'
    except ValueError:
        return ''


def group_and_rep(rowid):
    if rowid.endswith('-Avg'):
        return rowid[:-4], 'Avg'
    if '-' in rowid:
        base, suf = rowid.split('-', 1)
        return base, f'Rep {suf}'
    return rowid, 'Rep 1'


def build_standard(ole):
    rowids = parse_stream(ole, ['Standard Table', 'Column Data', 'RowID'])
    if not rowids:
        return []
    abs_vals = parse_stream(ole, ['Standard Table', 'Column Data', 'WL540.0 Modified'])
    assert len(rowids) == len(abs_vals), 'RowID/Absorbance length mismatch -- data format may differ'
    names = parse_config(ole, ['Standard Table', 'Column Configuration', 'Sample Name'])
    types = parse_config(ole, ['Standard Table', 'Column Configuration', 'Type'])

    rows = []
    for rid, abs_ in zip(rowids, abs_vals):
        name = names.get(rid, '')
        typ = types.get(rid, '')
        group, rep = group_and_rep(rid)
        rows.append([int(group) if group.isdigit() else group, rep, rid, name, typ,
                     derive_conc(name, typ), abs_])
    rep_order = {'Rep 1': 0, 'Rep 2': 1, 'Rep 3': 2, 'Avg': 3}
    rows.sort(key=lambda r: (r[0] if isinstance(r[0], int) else 9999, rep_order.get(r[1], 9)))
    return rows


def build_sample(ole):
    rowids = parse_stream(ole, ['Sample Table', 'Column Data', 'RowID'])
    if not rowids:
        return []
    abs_vals = parse_stream(ole, ['Sample Table', 'Column Data', 'WL540.0'])
    conc_vals = parse_stream(ole, ['Sample Table', 'Column Data', 'Conc'])
    names = parse_config(ole, ['Sample Table', 'Column Configuration', 'Sample Name'])
    types = parse_config(ole, ['Sample Table', 'Column Configuration', 'Type'])

    n = len(abs_vals)  # only the first n rowids (by position) have a stored reading
    rows = []
    for i, rid in enumerate(rowids[:n]):
        name = names.get(rid, '')
        typ = types.get(rid, '')
        group, _ = group_and_rep(rid)
        rows.append([int(group) if group.isdigit() else group, 'Avg (only reading stored)', rid, name, typ,
                     conc_vals[i] if i < len(conc_vals) else '', abs_vals[i]])
    rows.sort(key=lambda r: r[0] if isinstance(r[0], int) else 9999)
    return rows


def add_blocks(std_avg_rows):
    """Tag each calibration-curve group with a Block number: a new block
    starts whenever concentration resets to 0/blank after a non-zero
    reading, which is how repeated standard curves (one per student group)
    show up back-to-back in a file the LA kept appending to."""
    out, block, prev_conc = [], 1, None
    for r in std_avg_rows:
        conc = r[3]
        conc_f = float(conc) if conc not in ('', None) else 0.0
        if prev_conc is not None and conc_f == 0.0 and prev_conc != 0.0:
            block += 1
        out.append([block] + r)
        prev_conc = conc_f
    return out


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    path, prefix = sys.argv[1], sys.argv[2]
    ole = olefile.OleFileIO(path)

    header = ['Group', 'Replicate', 'RowID', 'Sample Name', 'Type', 'Conc (mg/L)', 'Absorbance (540nm)']

    std_rows = build_standard(ole)
    if std_rows:
        with open(f'{prefix}_standard_full.csv', 'w', newline='') as f:
            w = csv.writer(f); w.writerow(header); w.writerows(std_rows)
        std_avg = [r for r in std_rows if r[1] == 'Avg']
        std_avg_blocked = add_blocks([[r[0], r[3], r[4], r[5], r[6]] for r in std_avg])
        with open(f'{prefix}_standard_summary.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['Block', 'Group', 'Sample Name', 'Type', 'Conc (mg/L)', 'Absorbance (540nm)'])
            w.writerows(std_avg_blocked)
        n_blocks = std_avg_blocked[-1][0] if std_avg_blocked else 0
        print(f'Standard Table: {len(std_rows)} rows, {len(std_avg)} groups, {n_blocks} calibration-curve blocks')

    smp_rows = build_sample(ole)
    if smp_rows:
        with open(f'{prefix}_sample_full.csv', 'w', newline='') as f:
            w = csv.writer(f); w.writerow(header); w.writerows(smp_rows)
        with open(f'{prefix}_sample_summary.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['Group', 'Sample Name', 'Type', 'Conc (mg/L)', 'Absorbance (540nm)'])
            w.writerows([[r[0], r[3], r[4], r[5], r[6]] for r in smp_rows])
        print(f'Sample Table: {len(smp_rows)} rows')


if __name__ == '__main__':
    main()
