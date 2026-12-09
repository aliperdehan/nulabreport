# Licences in this repository

Each file has one licence, chosen by its role.

## LaTeX Project Public License 1.3c (or later)

`package/nulabreport.sty`, the LaTeX package itself. The text is in
[`LICENSE-LPPL-1.3c.txt`](LICENSE-LPPL-1.3c.txt); the file's header carries the notice,
the maintenance status (`maintained`) and the current maintainer. In short: you may use,
copy and modify it, and a modified copy distributed under the same name must be renamed
or clearly marked as changed.

## MIT licence

Everything else the author wrote: the scripts (`scripts/`, `tools/`), the Lua filters
(`package/metadata/*.lua`), the kit, the templates, the examples, the tests and the
documentation. The text is in [`LICENSE`](LICENSE).

## Bundled parts with their own licences

These keep the licence they came with; it is stated in each file or folder.

- `vendor/fonts/`: STIX Two, SIL Open Font License 1.1 (`vendor/fonts/OFL.txt`).
- `vendor/chemfig/`: `chemfig` and `simplekv`, LaTeX Project Public License (headers of
  the files).
- `package/metadata/ieee.csl`, `package/metadata/nu-labreport.csl`: Citation Style
  Language styles under Creative Commons Attribution-ShareAlike 3.0, as stated in their
  headers. The share-alike condition applies to these style files, not to the rest of the
  repository.

## Not covered by any licence here

- The name and the logo of Nazarbayev University (`package/assets/nu-logo*`,
  `package/office/nulabreport-logo-*`, `tests/reference/logo-*`). They belong to the
  university and are included only to render its house style.
- Chemical data (`package/library/chemicals.tex`, `package/library/nulab.bib`): facts, each
  with the source it was taken from; textbooks are cited, not reproduced. The pictures in
  `examples/tex/digitize-demo` and `examples/tex/spectra-demo` are synthetic.
