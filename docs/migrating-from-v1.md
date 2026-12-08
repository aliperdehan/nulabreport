# Converting an old report

How to move a copy of a v1 report to the v2 kit. Rebuild the original with the Git tag `v1-final`; work
on a copy only.


1. Build a legacy PDF for comparison. Work on a copy with the Markdown, parts, data, figures, TeX fragments and any
   customised bibliography or compound entries.
2. In the course or standalone report folder, create `.pdfmd/config.yaml` with `options:` and a two-space-indented
   `kit: nulabreport:MODE`. Choose `orgchem` for CHEM212L, `qca` for CHEM220L, `genchem` for CHEM101L or `prelab`
   for the checklist mode.
3. Put shared `author` and `instructor` in `.pdfmd/metadata.yaml`. Keep per-report fields such as `title`, `experiment`,
   `date`, `performed`, `group` and `unknown` in the report. For CHEM220L add the two course settings.

   ```yaml
   header-includes: ['\LabScheme{word}', '\labsetup{tableskip=1pt, captionskip=1pt}']
   ```

4. Compare the old preamble and defaults with the selected kit. Carry intentional local TeX settings into
   `header-includes` in their original order. Remove the package load and shared compound-library input that the
   kit supplies. Keep report-specific inputs, including any `tex/` files.
5. Remove the package-equivalent `metadata.yaml`, `nulab.bib`, `nulabreport.lua`, `chemicals.tex` and superseded
   `preamble.tex` from the copy, whether at the root or in `metadata/`. Remove `metadata/` if it is empty.
6. Run `pdfmd --no-cache --verbose report.md`. Compare cover fields, section order, figures, tables and captions with
   the legacy PDF. The orgchem kit drops the printed group when replacing the old inline form with its title page.
   The qca kit drops the instructor, course, section, unknown number and separate submission date from the old title
   page. Keep using the v1 tag `v1-final` for a report that loses content.
