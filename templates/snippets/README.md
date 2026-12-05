# Snippets

Paste-ready markdown for the constructs a report needs most, each one a file
you copy into a part (or a single-file report) and edit. Every file opens with
an HTML comment saying what it is, what to replace, and what it needs; the
comment is invisible in the PDF.

| File | For |
|---|---|
| `01-chemicals-table.md` | the Chemicals table, `\chemicals{...}` |
| `02-equation-and-reaction.md` | a numbered equation and reaction, referred to with `\cref` |
| `03-table.md` | an ordinary table with a caption and a label |
| `04-figure-photo.md` | a photograph or scan as a numbered figure |
| `05-scheme-from-file.md` (+ `tex/scheme-example.tex`) | a scheme kept in its own file and pulled in with a bare `\input` |
| `06-ir-spectrum.md` | one IR spectrum, `\irspectrum` |
| `07-ir-compare-and-overlay.md` | two spectra stacked or overlaid |
| `08-ir-stack-page.md` | many spectra on a page of their own, `\irspectrumpage` |
| `09-chromatogram.md` | a GC chromatogram |
| `10-titration-curve.md` | a titration curve, `\labplot[kind=titration]` |
| `11-normal-curve.md` | the normal curve of a set of results with its 95 % confidence interval (CHEM220L LR2) |
| `12-moved-block.md` | text kept in the report but moved to the Appendix, `.moved` |
| `13-citation-and-footnote.md` | `[@key]`, a locator, a footnote |
| `14-landscape-page.md` | a wide figure on a landscape page |
| `15-tlc-plates.md` | three TLC plate contours in a row (CHEM212L LR4-5) |
| `16-structure-beside-text.md` | a chemical structure beside the paragraph about it, `sidefigure` (CHEM220L LR2) |
| `17-calibration-curve.md` | an `irspec session` calibration figure with a cross-reference |

Anything with several arguments (`\irspectrum`, `\chemicals`, a `tikzpicture`)
must sit in a ` ```{=latex} ` fence: bare in markdown, pandoc cuts the call at
its first brace group. The snippets name the paths a real report uses
(`ir/plain/`, `gc/`, `photos/`, `tlc/contour/`, `tex/`, `csv/calibration/`), relative to the folder
that holds `report.md`.

`bash check.sh` builds all of them into a throwaway report (using the
package's own example data) and fails if any construct stops compiling or any
reference is left undefined; the smoke test runs it too.
