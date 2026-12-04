# SDSs/ — vendor Safety Data Sheets

The third source for `chemicals.tex`, next to PubChem (`../parsed/`) and the
CRC Handbook (`../crc/`). An SDS is usually where a flash point, an OSHA
classification or a supplier's measured mp/density comes from when PubChem
has none.

| File | What it is |
|---|---|
| `*.pdf` | The SDSs themselves, under the vendor's own download name |
| `sds_index.tsv` | One row per SDS: file, product, CAS, catalogue numbers, revision, bib key |
| `sds.py` | Lookup helper: `index`, `props`, `section`, `find` |

## Adding an SDS

1. **Download it** from the vendor (so far all Fisher Scientific:
   fishersci.com product page → "SDS") and drop it here. Keep the download
   name; don't rename it.
2. **Check it's the one you think.** `python3 sds.py props <CAS>` prints the
   product, revision and the values `chemicals.tex` uses. Look at its CAS
   number and grade: an SDS describes one supplier's product, which can
   differ from PubChem's record (a mixture grade, a different isomer's CAS).
3. **Verify the url, then add the bib entry.** Fisher's SDS link is
   `https://www.fishersci.com/store/msds?partNumber=<PN>&productDescription=<NAME>&vendorId=<VN>&countryCode=US&language=en`.
   Fetch it with `curl -sSL -A 'Mozilla/5.0' -o check.pdf '<url>'` and
   `cmp check.pdf <file>`: cite it only if it is byte-identical. The part
   number isn't always a catalogue number on the sheet: Thermo Fisher
   (Alfa Aesar) catalogue A13538, 100 g, is Fisher part `AAA1353836`;
   `A13538` alone returns JSON, not a PDF. Name the entry
   `sds-<chemicals.tex key>` in `nulab.bib` (which is
   `../../nulab.bib` relative to this folder), and write "Downloaded locally as
   pubchem/SDSs/<file>" in its comment. `sds.py` links the SDS to its
   entry through that line (or through a `partNumber=` that matches a
   catalogue number). Copy the revision date and number into `note`.
4. **Use it in `chemicals.tex`** under the several-sources convention (the
   `khp` entry is the model): list every source in `source = {...}`, and
   say field by field in the entry's comment which source each value
   comes from and where the sources agree or differ.
5. `python3 sds.py index` to refresh `sds_index.tsv`.

## Commands

`SDS` is a file name, a CAS number, or a regex matching one product name.

```sh
python3 sds.py index                      # rebuild sds_index.tsv and print it
python3 sds.py props 140-10-3             # flash point, mp, bp, density, solubility,
                                          # MW, OSHA classification, NFPA
python3 sds.py section 'methyl cinnamate' 9   # one whole section
python3 sds.py find 'flash point'         # every matching line, with its section
```

Optional alias for `~/.zshrc`:

```sh
alias sds='python3 ~/dev/tex/nulabreport/package/library/pubchem/SDSs/sds.py'
```

Text comes from `pdftotext -layout` (poppler), run fresh each time, so
there is no text layer to rebuild.

## Reading an SDS value

- **Cite the section.** Values appear in Section 9 (physical and chemical
  properties) and, for the flash point, in Section 5 as well. Classification
  is Section 2. `props` shows which line each value came from.
- **"No information available" and "No data available" mean no value.**
  Write `---` for it in `chemicals.tex`. Don't fill it from another
  source unless you name that source.
- **OSHA HazCom is not GHS.** A US SDS classifies under OSHA HazCom (2012
  or 2024 edition), and PubChem aggregates GHS notifications. They often
  disagree (KHP: PubChem's GHS gives serious eye damage; the SDS says "not
  hazardous"). Both are right under their own framework: give both, and
  say which is which.
- **Density or specific gravity comes with a temperature, when there is
  one.** Methyl cinnamate's `1.042 @ 36°C` is the melt, and is the same
  figure as crc97's.

## What's here (2026-09-28)

| File | Product | bib |
|---|---|---|
| `POTassium-HYDROGEN-PHTHALATE.pdf` | Potassium hydrogen phthalate (Acros AC177121000) | `sds-khp` |
| `TETRABUTYLAMMONIUM-HYD-50G.pdf` | Tetrabutylammonium hydrogen sulfate (Acros) | `sds-tbahs` |
| `TRANS-CINNAMIC-ACID--99---100G.pdf` | trans-Cinnamic acid (Thermo Fisher A13538) | `sds-trans-cinnamic-acid` |
| `AC279765000.pdf` | Methyl cinnamate (Acros AC279765000) | `sds-methyl-trans-cinnamate` |
| `PHENCYCLONE.pdf` | Phencyclone (Thermo Fisher L00108; Fisher part AAL0010803) | `sds-phencyclone` |

`sds_index.tsv` is the up-to-date list.
