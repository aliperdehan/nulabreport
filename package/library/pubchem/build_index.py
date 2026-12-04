#!/usr/bin/env python3
"""Rebuild chemicals_index.tsv from every COMPOUND_CID_*.json and
REFCHEM_RefChemID_*.json PubChem PUG-View dump in this folder (freshly
dropped, unparsed ones) and in parsed/ (already turned into
chemicals.tex/nulab.bib entries). REFCHEM_RefChemID_* records are PubChem's
"reference chemical" type, used for mixtures/fractions that don't have a
single-structure CID (e.g. petroleum ether) -- their RecordNumber is a
RefChemID, not a CID, so it's stored in the cid column as "RefChem:<id>" to
keep it unambiguous. See CLAUDE.md for the workflow this is one step of. Run
with no arguments from anywhere; paths are fixed relative to this script's
own location.
"""
import json
import glob
import re
import os

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(SRC_DIR, "chemicals_index.tsv")
MAX_ALIASES = 25

def clean(s):
    return re.sub(r"\s+", " ", s).strip().replace("\t", " ")

def find_section(sections, heading):
    for s in sections:
        if s.get("TOCHeading") == heading:
            return s
    return None

def get_strings(section):
    out = []
    for info in section.get("Information", []):
        for sm in info.get("Value", {}).get("StringWithMarkup", []):
            out.append(sm.get("String", ""))
    return out

paths = sorted(
    glob.glob(os.path.join(SRC_DIR, "COMPOUND_CID_*.json"))
    + glob.glob(os.path.join(SRC_DIR, "parsed", "COMPOUND_CID_*.json"))
    + glob.glob(os.path.join(SRC_DIR, "REFCHEM_RefChemID_*.json"))
    + glob.glob(os.path.join(SRC_DIR, "parsed", "REFCHEM_RefChemID_*.json"))
)

rows = []
for path in paths:
    with open(path) as f:
        data = json.load(f)
    rec = data["Record"]
    record_type = rec.get("RecordType")
    num = rec.get("RecordNumber")
    cid = f"RefChem:{num}" if record_type == "RefChemID" else num
    title = clean(rec.get("RecordTitle", ""))

    names_sec = find_section(rec.get("Section", []), "Names and Identifiers")
    formula = ""
    cas = ""
    synonyms = []
    if names_sec:
        sub = names_sec.get("Section", [])

        mf_sec = find_section(sub, "Molecular Formula")
        if mf_sec:
            vals = get_strings(mf_sec)
            if vals:
                formula = clean(vals[0])

        other_ids = find_section(sub, "Other Identifiers")
        if other_ids:
            cas_sec = find_section(other_ids.get("Section", []), "CAS")
            if cas_sec:
                vals = get_strings(cas_sec)
                if vals:
                    cas = clean(vals[0])

        syn_sec = find_section(sub, "Synonyms")
        if syn_sec:
            dep_sec = find_section(syn_sec.get("Section", []), "Depositor-Supplied Synonyms")
            if dep_sec:
                synonyms = [clean(s) for s in get_strings(dep_sec)]

    if not synonyms:
        # RefChemID records carry a top-level "Synonyms" section instead of
        # Names and Identifiers > Synonyms > Depositor-Supplied Synonyms.
        top_syn_sec = find_section(rec.get("Section", []), "Synonyms")
        if top_syn_sec:
            synonyms = [clean(s) for s in get_strings(top_syn_sec)]

    seen = set()
    aliases = []
    for s in synonyms:
        key = s.lower()
        if key in seen:
            continue
        if s == cas:
            continue
        seen.add(key)
        aliases.append(s)
        if len(aliases) >= MAX_ALIASES:
            break

    rows.append({
        "cid": cid,
        "name": title,
        "formula": formula,
        "cas": cas,
        "aliases": "; ".join(aliases),
    })

seen_cids = set()
deduped = []
for r in rows:
    if r["cid"] in seen_cids:
        print(f"WARNING: duplicate CID {r['cid']} ({r['name']}) — check for a stray copy in both root and parsed/")
        continue
    seen_cids.add(r["cid"])
    deduped.append(r)
rows = deduped
# Numeric CIDs sort first (by value); RefChem:<id> strings sort after, alphabetically.
rows.sort(key=lambda r: (1, str(r["cid"])) if isinstance(r["cid"], str) else (0, r["cid"]))

with open(OUT_PATH, "w") as f:
    f.write("cid\tname\tformula\tcas\taliases\n")
    for r in rows:
        f.write(f"{r['cid']}\t{r['name']}\t{r['formula']}\t{r['cas']}\t{r['aliases']}\n")

print(f"Wrote {len(rows)} rows to {OUT_PATH}")
