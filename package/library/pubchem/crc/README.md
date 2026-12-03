# crc/ — searchable CRC Handbook (97th ed.)

Tools for looking up values in `../CRC_Handbook_of_Chemistry_and_Physics_97.pdf`
(2643 pages, bib key `crc97`) without scrolling through it.

| File | What it is |
|---|---|
| `crc97.txt` | The handbook's full text layer, with one `--- Page N (label) ---` line per page |
| `crc.py` | Lookup helper: `find`, `row`, `page`, `toc` |

In a marker such as `--- Page 600 (3-462) ---`, **600** is the PDF page (what a
viewer's page box shows) and **3-462** is the page printed in the book, which
is the one you cite.

## Setup

`crc.py` needs PyMuPDF (`pip install pymupdf`) for the `row` command. The other
commands only read `crc97.txt`.

Optional alias for `~/.zshrc`:

```sh
alias crc='python3 ~/dev/tex/nulabreport/package/library/pubchem/crc/crc.py'
```

To rebuild `crc97.txt` (takes ~30 s; needs batchocr 1.1.0 or newer for the
page markers), run from `pubchem/`:

```sh
batchocr CRC_Handbook_of_Chemistry_and_Physics_97.pdf -o crc/crc97.txt --force
```

## Commands

`PATTERN` is a case-insensitive Python regex. `-s N` limits results to printed
pages `N-…`, i.e. to Section N.

```sh
crc toc solubility          # search the book's own table of contents
crc find 877-24-7           # every matching line, with its printed and PDF page
crc row 877-24-7 -s 3       # the table row itself, labelled by column
crc page 3-462              # one whole page, by printed label (or PDF page number)
```

`row` also takes `--max N` (pages to show, default 5) and `--max-rows N` (rows
per page, default 4).

Example:

```
$ crc row 877-24-7 -s 3
==== p. 3-462 (pdf 600) ====
  3-462  Physical Constants of Organic Compounds
  No.          9097
  Name         Potassium hydrogen phthalate
  Synonym      Potassium biphthalate
  Mol. Form.   C8H5KO4
  CAS RN       877-24-7
  Mol. Wt.     204.222
  den g cm^–3  1.636^25
  Solubility   s H2O; sl EtOH
```

Cite a value as "crc97, <table title>, No. <entry>, p. <label>". For example,
`chemicals.tex` cites KHP's density as "No. 9097, p. 3-462: 1.636 @ 25 degC".

## How to search

1. **Search by CAS number, not by name.** The CRC files compounds under
   systematic names: phenacetin is "N-(4-Ethoxyphenyl)acetamide", silver
   nitrate is "Silver(I) nitrate". `../chemicals_index.tsv` has the CAS
   number for every downloaded PubChem record.
2. **Narrow to a section with `-s`.** The sections used most are:
   - 3: Physical Constants of Organic Compounds
   - 4: Physical Constants of Inorganic Compounds (plus a CAS-number index)
   - 5: thermochemistry, electrochemistry, and solubility tables (Ksp, pKa,
     aqueous solubility)
   - 6: fluid properties
   - 15: practical laboratory data
   - 16: health and safety

   Use `crc toc <word>` to find which page a table starts on.
3. **Look up abbreviations and bracketed numbers on the section intro page**
   (e.g. `crc page 3-1`). That covers solubility terms such as `sl`, `vs`,
   `msc`, `i` and `reac`, physical-form terms such as `mcl pr` and `hyg`, and
   numbers like `48.0(0.2)`. Check there before quoting one.

## Don't copy values from plain text

`crc97.txt`, `grep` and `pdftotext` are fine for **finding** a row. Take the
**values** from `crc row` or the PDF itself, because plain text loses two
things:

- **Superscripts are flattened into the number.** A superscript gives the
  measurement temperature, and in plain text it runs into the value:
  - `1.63625` is really 1.636 at 25 °C
  - `0.927520` is really 0.9275 at 20 °C
  - `5520` (NaBH₄ solubility) is really 55 g/100 g H₂O at 20 °C
- **Empty columns disappear**, so you can't tell which column a value belongs
  to. Phenacetin's row has one number after its melting point, `1.571`.
  Checked against the rendered page (2026-09-27), that is the **refractive
  index n_D**, not the density. The CRC gives no density for phenacetin.

`crc row` reads the PDF's layout, so it keeps superscripts (`1.636^25`) and
assigns each value to its column header.

## Raw grep/sed/awk recipes

All of these rely on marker lines starting with `--- Page`:

```sh
grep -n '877-24-7' crc97.txt                                    # find the line (no page)
awk '/^--- Page /{p=$0} /877-24-7/{print p; print}' crc97.txt   # match plus its page marker
sed -n '/^--- Page 600 /,/^--- Page 601 /p' crc97.txt           # print PDF page 600
grep -c '^--- Page ' crc97.txt                                  # sanity check: 2643
```

## Limitations of `crc row`

- **Column labels only appear for tables with an entry-number column** (the
  Section 3 and 4 compound tables). Other tables, such as 5-35 or Section 6,
  show the page's header lines and then the plain row, with superscripts still
  marked `^`.
- **A few merged header labels have a stray space**, e.g. `Sol. in g/100 g H2 O`.
- **Some tables repeat the compound name on every row** (e.g. virial
  coefficients, 6-48). Tighten the pattern to get one row, or raise
  `--max-rows`.
- **Always confirm a value you'll cite against the rendered page.**
