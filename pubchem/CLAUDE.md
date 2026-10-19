# pubchem/ — PubChem record cache for nulabreport's chemical library

This folder is a scratch cache of downloaded PubChem PUG-View JSON records
(`COMPOUND_CID_<cid>.json`), used to populate the shared compound library at
`../chemicals.tex` (`~/dev/tex/nulabreport/chemicals.tex`) and its matching
citations in `../nulab.bib`. It is not itself part of any report.

**Moved here 2026-10-19** from `Fall26/CHEM212L/pubchem` (OneDrive), since the
library serves every course. Only the scripts, the docs and the two small
indexes (`chemicals_index.tsv`, `SDSs/sds_index.tsv`) are in git. `.gitignore`
keeps out the PubChem JSONs (`parsed/` and the root), `crc/crc97.txt` and every
`*.pdf`, to keep the repo small and the CRC Handbook and vendor SDSs, which are
copyrighted, off GitHub. On a new machine: `python3 fetch.py --restore` rebuilds
`parsed/` from `chemicals_index.tsv`; each SDS is re-downloaded from the url in
its `sds-*` bib entry; the CRC PDF is the user's own copy (see below).

## Layout

- **Root** — freshly dropped `COMPOUND_CID_*.json` (or `REFCHEM_RefChemID_*.json`
  — see the note on record types below) files that have **not** been turned
  into a `chemicals.tex` entry yet. Should normally be empty; if it isn't,
  someone downloaded records and didn't finish the workflow below.
- **`parsed/`** — every record that already has a `\DeclareChemical` entry in
  `chemicals.tex` and a matching `pubchem-*` entry in `nulab.bib` (or was
  investigated and found unusable — see Known gaps below). 89 records as of
  2026-10-19.
- **`chemicals_index.tsv`** — one row per CID across root + `parsed/`:
  `cid, name, formula, cas, aliases` (up to 25 depositor-supplied synonyms).
  This is the fast lookup — `grep -i "some name or CAS number"
  chemicals_index.tsv` — for "do I already have this compound downloaded, and
  under what CID/key in chemicals.tex", instead of grepping 60+ multi-MB JSON
  files or `head`-ing them one at a time.
- **`build_index.py`** — regenerates `chemicals_index.tsv` from whatever JSON
  is currently in root + `parsed/`. Safe to rerun any time; it always
  overwrites the TSV from scratch and warns on a duplicate CID (root vs.
  `parsed/` both holding a copy).

- **`fetch.py`** — `fetch.py CID...` downloads new records into the root (the
  `curl` method under "Fetching new records", with retries and a pause);
  `fetch.py --restore [--dry-run]` re-fetches every record in
  `chemicals_index.tsv` that is missing from root and `parsed/`. A restored
  record is PubChem's current version (checked 2026-10-19: CID 8473 came back
  byte-identical to the cached copy, but a newer Modify Date is possible).
- **`CRC_Handbook_of_Chemistry_and_Physics_97.pdf`** (bib key `crc97`) is a
  **symlink** to the user's copy in `Fall26/CHEM212L/palleros/` (the real file
  is not in this folder or in git; `crc.py` looks for it here, so keep the
  link). **`crc/`** — `crc/crc97.txt` is its full text layer with one
  `--- Page N (label) ---` marker per page (N = PDF page, label = printed
  page such as `3-462`), rebuilt with
  `batchocr CRC_Handbook_of_Chemistry_and_Physics_97.pdf -o crc/crc97.txt`
  (batchocr ≥ 1.1.0, ~30 s). `crc/crc.py` looks things up in it:
  `find PATTERN [-s SECTION]` (grep with printed page),
  `row PATTERN [-s SECTION]` (rebuilds the table row from the PDF, labelled
  by column, superscripts restored), `page LABEL`, `toc [PATTERN]`.
  **Don't read CRC table values off plain `pdftotext`/grep output.** It
  flattens superscripts (`1.63625` is 1.636 at 25 °C, `5520` is 55 g/100 g
  at 20 °C) and drops empty columns. Phenacetin's lone `1.571` is n_D, not
  density (checked against the rendered page 2026-09-27), so the CRC does
  not fill that density gap. `row` and `page` read the PDF itself, so the
  text layer alone is not enough (it has no superscripts and drops empty
  columns). Use `crc.py row`, and cite as
  "crc97, <table>, No. <entry>, p. <label>", like the KHP entry does.
- **`SDSs/`** — vendor Safety Data Sheets (so far all Fisher/Thermo
  Fisher/Acros), the third source after PubChem and the CRC: usually where
  a flash point or an OSHA classification comes from when PubChem has none.
  `SDSs/sds.py` looks things up in them (`props <CAS>`, `section <SDS> 9`,
  `find PATTERN`, `index`), and `SDSs/sds_index.tsv` lists each SDS with its
  `sds-<key>` bib entry. **Read `SDSs/README.md` before adding one:** the
  bib url must be re-fetched and byte-identical to the local PDF, and the
  entry's comment must name the local file.

## Fetching new records

PubChem's compound **web pages can't be scraped** — they render client-side,
so a plain fetch returns only a "JavaScript is required" shell. The actual
data is served as JSON by the **PUG View** REST API:

```
https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/<CID>/JSON
```

**Working method, from a shell that can reach `pubchem.ncbi.nlm.nih.gov`**
(confirmed end-to-end 2026-09-19 — the CID 516892/23676735 pulls below used
exactly this):

```bash
CID=<cid>
curl -sS --fail --retry 5 --retry-delay 3 --retry-all-errors \
  -o "COMPOUND_CID_${CID}.json" \
  "https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/${CID}/JSON/?response_type=save&response_basename=COMPOUND_CID_${CID}"
python3 -c "import json; json.load(open('COMPOUND_CID_${CID}.json'))"  # validate
```

- The domain needs to be allowed for whatever shell/tool is doing the
  fetching — it wasn't reachable by default in the claude.ai chat sandbox
  this was first tried from (see below).
- Quote the URL (it contains `&`); `--retry-all-errors` needs curl ≥ 7.71.
- Treat `PUGVIEW.ServerBusy` as transient and retry with backoff. Be polite
  in general — PubChem rate-limits (roughly 5 req/s; check their usage-policy
  page before batch-pulling many CIDs) — add a short sleep between compounds.
- `?response_type=save&response_basename=...` is what PubChem's own web
  "Download" button uses, and produces byte-for-byte the same filename
  convention this folder already follows (`COMPOUND_CID_<cid>.json`).

**What doesn't work, if only a browser-style fetch/WebFetch tool is
available** (tested in a claude.ai chat session, no shell):
- Fetching the compound web page directly — JS shell only, no data.
- Fetching a self-constructed PUG View URL — some fetch tools refuse URLs
  the model invented itself rather than one present in the conversation or a
  search result.
- `?response_type=save&...` — served as `application/save-to-disk`; a
  browser-fetch tool typically can't read that, only `[binary data]`.
- `?response_type=display&...` **does** work as a fallback (returns
  `text/plain` JSON) if the URL is supplied by the user rather than
  constructed, but can get truncated partway through on a large record (seen
  cutting off mid-Literature-section) — validate the JSON parses and check
  `Record.Section` actually reaches `Classification` at the end before
  trusting it's complete.
- Cached/search-snapshot copies of PubChem pages: partial, and can be a
  stale record version (a Modify Date months behind the live one was seen).
  Don't rely on these for numbers going into `chemicals.tex`.

**JSON shape**, if unfamiliar (see the file-structure notes at the top of
this doc's workflow steps below for exactly which headings to read): top
level is `Record` with `RecordType`, `RecordNumber`, `RecordTitle`,
`Section` (the tree), `Reference` (provenance list, joined via each
`Information` item's `ReferenceNumber`). Not everything is inline — some
items carry `ExternalTableName`/`ExternalDataURL` instead of an inline
`Value` (e.g. ToxValDB toxicity tables); those aren't in the JSON at all and
would need a separate fetch, but nothing in `chemicals.tex`'s field set has
needed one of those yet.

## Filing downloads: `mv`, never `cp`

A record or SDS the user has downloaded (usually into `~/Downloads`) is
**moved** into place: `COMPOUND_CID_*.json` into this folder's root and then
`parsed/`, an SDS PDF into `SDSs/`. Use `mv`, not `cp`: a copy leaves a
duplicate in Downloads that the user then has to ask about and trash. If a
copy was made anyway, `trash` the original (never `rm`).

## Workflow for a freshly dropped record

When new `COMPOUND_CID_*.json` files show up in root (fetched by hand per
above, or dropped in from wherever they were downloaded):

1. **Regenerate the index** so the new CID/name/CAS/aliases are greppable:
   `python3 build_index.py`
2. **Pull the values.** Open the JSON's `Record.Section` tree:
   `Names and Identifiers > Molecular Formula` (mm),
   `Chemical and Physical Properties > Computed Properties > Molecular Weight`,
   `Chemical and Physical Properties > Experimental Properties > {Melting
   Point, Boiling Point, Density, Solubility, Flash Point}`,
   `Safety and Hazards > Hazards Identification > GHS Classification` (hazard
   statements). Prefer a room-temperature (~20–25 °C) figure when a property
   has several; note when you didn't in a comment. **If a property genuinely
   isn't on the record** (some CIDs — e.g. 11573, 14502, 61143 in this batch —
   carry only a Kovats GC index and a dead SpringerMaterials link, nothing
   else), leave it as `---` in `chemicals.tex` and say so in a comment. Do
   **not** fill a gap with a value from general chemistry knowledge that
   wasn't actually read off the record — that's exactly the
   citation-laundering pattern already flagged for phenacetin's density
   (see the comment on that entry). A gap PubChem leaves can be filled
   from a *named* second source: the CRC (`crc/crc.py row <CAS>`) or a
   vendor SDS (`SDSs/sds.py props <CAS>`). Then follow the several-sources
   convention (the `khp` entry is the model): every source in `source =
   {...}`, and a field-by-field comment saying which value came from where
   and where the sources agree or disagree.
3. **Add the `\DeclareChemical` entry** to `chemicals.tex`, matching the
   existing field conventions (see the header comment at the top of that
   file, and the "Backlog batch, 2026-09-18" section for a worked set of 22
   examples covering gases, decomposing solids, water-reactive solids, and
   data-poor records).
4. **Add the matching `@misc{pubchem-<key>, ...}` entry** to `nulab.bib`,
   with the CID spelled out in the `title` field (not left implicit) —
   several older entries shipped without a CID in the title because
   PubChem's REST interface had refused automated verification at the time;
   those all got backfilled 2026-09-18 once the actual downloaded JSON was
   cross-checked against `chemicals_index.tsv`. Don't repeat that gap.
5. **Move the JSON into `parsed/`** once both files are updated, so root goes
   back to empty and stays the "what's new, unprocessed" signal.
6. Rerun `python3 build_index.py` once more if step 5 changed anything the
   index cares about (it doesn't — moving a file doesn't change its content —
   but it's a cheap sanity check that the TSV row count still matches).

**A second PubChem record type exists: `RefChemID`.** Discovered 2026-09-23
via a `REFCHEM_RefChemID_<id>.json` dropped in from a browser session
(`Record.RecordType` is `"RefChemID"`, not `"CID"`) — PubChem's "reference
chemical" type, used for mixtures/fractions that don't have a single
structure (this is how petroleum ether, previously a known gap below, turned
out to be coverable after all — RefChemID 905417). Differences from a normal
compound record, both already handled in `build_index.py`:
- The endpoint is `.../rest/pug_view/data/refchem/<id>/JSON` (confirmed
  reachable, 2026-09-23), not `.../data/compound/<CID>/JSON`; there's no
  browsable `/compound/<id>`-style page for it, so cite the PUG-View JSON
  URL itself in `nulab.bib`.
- `Synonyms` is a top-level `Record.Section` entry, not nested under `Names
  and Identifiers > Synonyms > Depositor-Supplied Synonyms`, and there's no
  `Molecular Formula` subsection (a mixture has none).
- `chemicals_index.tsv`'s `cid` column stores these as `RefChem:<id>` (a
  format PubChem's own synonym lists already use as a cross-reference on
  plenty of ordinary compound records, e.g. grep the TSV for `RefChem:` on
  any CID row) so they're never mistaken for a numeric CID.
- Because a RefChemID record describes a mixture, its own physical-property
  figures may describe a different real-world blend than the specific
  reagent-grade product a report would actually cite under the same CAS
  number (petroleum ether's RefChemID record is a broad NIOSH industrial
  spec, C5–C13, bp up to 238 °C — not the common C5–C6, bp 35–60 °C lab
  solvent). Don't assume a RefChemID record's mp/bp/density apply to "the"
  lab reagent without checking a grade-appropriate source (CRC, vendor SDS)
  first — see the `petroleum-ether` entry's comment in `chemicals.tex` for
  a worked example of flagging this rather than conflating the two.

## Known gaps (as of 2026-09-23)

- **"Petroleum ether"** — the old `chemicals_extracted.md` (now moved to
  `.../CHEM211L/labreports/appendix/`, see below) once cited CID 23005 for
  this. The actual downloaded record at that CID
  (`parsed/COMPOUND_CID_23005.json`) is a completely unrelated compound,
  *2-[bis(2-hydroxyethyl)amino]-1-(4-chlorophenyl)-2-phenylethanone* —
  petroleum ether is a hydrocarbon mixture/fraction, not a single PubChem
  **compound**. RESOLVED 2026-09-23 for the data gap, though not for
  citation status: PubChem does carry it under a different record type
  (RefChemID 905417 — see the "second record type" note above), now in
  `parsed/REFCHEM_RefChemID_905417.json` with a `petroleum-ether` entry in
  `chemicals.tex`/`pubchem-petroleum-ether` in `nulab.bib`. No report has
  been confirmed to actually cite it, though — `chemicals_extracted.md`'s
  old LR2 attribution was superseded by a later finding that petroleum
  ether isn't used in LR1-2's build (`docs/CHANGELOG.md` v1.8.0 notes) — so
  it's now in the same "ready if needed, unconfirmed citation" state as the
  four entries below rather than fully out of this list.
- Four entries — **ammonia, manganese dioxide, sodium borohydride,
  cinnamyl alcohol** (added 2026-09-18) — have a downloaded record and a
  `chemicals.tex`/`nulab.bib` entry, but no report was found citing them.
  Not pursued: searching the course folders for citing reports takes too
  long, so don't (the author's instruction, 2026-10-12); update a leading
  comment only if the author names the report. (KHP, added
  2026-09-19, is now confirmed cited by CHEM220L LR2; its leading comment
  has been updated accordingly and it is out of this gap list. Phenolphthalein,
  CID 4764, was added 2026-09-19 for the same report — both the KHP
  standardization and the unknown titration.)

## History

`chemicals_extracted.md`, which used to live in this folder (a one-off
extraction of chemical references from an old `oldreports.zip`), was moved to
`/Users/aliperdekhan/Library/CloudStorage/GoogleDrive-myfoldernis@gmail.com/My
Drive/Lessons/Y1/Summer26/CHEM211L/labreports/appendix/` on 2026-09-18 — it's
CHEM211L-appendix material, not CHEM212L/pubchem working state, and everything
still-relevant in it (the LR1–LR8 per-report reference lists, the compounds
deliberately left uncited, the petroleum-ether CID mismatch) has been folded
into `nulab.bib`/`chemicals.tex`/this file.

A second stray file, `pubchem_pug_view_fetching_notes.md` (written 2026-09-18
from a claude.ai chat session testing PUG View fetch methods against CID
23676735/KHP), was found in `~/Downloads` on 2026-09-19 alongside the
sodium-bicarbonate and KHP JSON it had been used to fetch. Its findings are
folded into the "Fetching new records" section above; the original file was
`trash`ed once folded in (its content was notes-about-a-method, not a
compound record, so nothing further belonged in `parsed/`).
