# nulabreport

An unofficial LaTeX package and pdfmd kit for writing Nazarbayev University
chemistry lab reports in Markdown. It turns a plain `report.md` into a report laid
out as the Department of Chemistry's forms and templates ask: title block, header
and footer, headings, ruled and booktabs tables, a chemicals table, schemes, IR
spectra and chromatograms plotted straight from CSV, and citations. The same kits
build pre-lab sheets, slide decks and PHYS161 reports (two looks, IEEE citations).
It is not affiliated with or endorsed by the university; see [NOTICE.md](NOTICE.md).

The reports are built with [`pdfmd`](https://github.com/aliperdehan/pdfmd)
(`pip install pdfmd-cli`), a wrapper around pandoc that finds the metadata,
preamble, filter and a working PDF engine by itself. Use `pdfmd`, never a bare
`pandoc` command: the title-page fields and the rest of the setup are added by
`pdfmd`, and a bare run silently leaves them out.

## Gallery

One dummy report per style, written in Markdown and built with `pdfmd`. Click a page for
the whole PDF. The text and the numbers are made up; the only real data are the two IR
spectra (trans-cinnamaldehyde and cinnamyl alcohol, the author's own scans). The sources
are in [`examples/showcase/`](examples/showcase/), and `bash examples/showcase/build.sh`
rebuilds them.

<table>
<tr>
<td align="center"><a href="examples/showcase/orgchem.pdf"><img src="docs/img/orgchem-cover.png" width="200" alt="Organic chemistry report: title page"></a><br>Organic chemistry<br><sub>title page</sub></td>
<td align="center"><a href="examples/showcase/orgchem.pdf"><img src="docs/img/orgchem-method.png" width="200" alt="Organic chemistry report: scheme, equation and chemicals tables"></a><br>Organic chemistry<br><sub>scheme, equation, chemicals tables</sub></td>
<td align="center"><a href="examples/showcase/orgchem.pdf"><img src="docs/img/orgchem-results.png" width="200" alt="Organic chemistry report: calculations and results"></a><br>Organic chemistry<br><sub>calculations, results</sub></td>
<td align="center"><a href="examples/showcase/orgchem.pdf"><img src="docs/img/orgchem-ir.png" width="200" alt="Organic chemistry report: two IR spectra compared"></a><br>Organic chemistry<br><sub>IR comparison, band table</sub></td>
</tr>
<tr>
<td align="center"><a href="examples/showcase/qca.pdf"><img src="docs/img/qca-calibration.png" width="200" alt="Quantitative analysis report: calibration line"></a><br>Quantitative analysis<br><sub>fancy look: booktabs, calibration line</sub></td>
<td align="center"><a href="examples/showcase/qca-plain.pdf"><img src="docs/img/qca-plain-page.png" width="200" alt="Quantitative analysis report, plain look with a ruled grid table"></a><br>Quantitative analysis<br><sub>plain look: Word colours, grid tables</sub></td>
<td align="center"><a href="examples/showcase/genchem.pdf"><img src="docs/img/genchem-page.png" width="200" alt="General chemistry report"></a><br>General chemistry<br><sub>the department's outline, ruled grid tables</sub></td>
<td align="center"><a href="examples/showcase/biochem.pdf"><img src="docs/img/biochem-page.png" width="200" alt="Biochemistry report"></a><br>Biochemistry<br><sub>Word-form layout, SDS-PAGE gel</sub></td>
</tr>
<tr>
<td align="center"><a href="examples/showcase/phys.pdf"><img src="docs/img/phys-cover.png" width="200" alt="Physics report: title page"></a><br>Physics<br><sub>title page, <code>look: latex</code></sub></td>
<td align="center"><a href="examples/showcase/phys.pdf"><img src="docs/img/phys-page.png" width="200" alt="Physics report: equations, table and fit"></a><br>Physics<br><sub>equations, table, fit, IEEE references</sub></td>
<td align="center"><a href="examples/showcase/phys-word.pdf"><img src="docs/img/phys-word-cover.png" width="200" alt="Physics report: the Word-look title page"></a><br>Physics<br><sub>title page, <code>look: word</code></sub></td>
<td align="center"><a href="examples/showcase/prelab.pdf"><img src="docs/img/prelab-page.png" width="200" alt="Pre-lab sheet with a checklist"></a><br>Pre-lab sheet<br><sub>bench checklist with fields to fill in</sub></td>
</tr>
</table>

Slides use the same look in a 16:9 deck (`kit: nulabreport:pres`):

<table>
<tr>
<td align="center"><a href="examples/showcase/slides.pdf"><img src="docs/img/slides-title.png" width="260" alt="Slide deck: title slide"></a></td>
<td align="center"><a href="examples/showcase/slides.pdf"><img src="docs/img/slides-scheme.png" width="260" alt="Slide deck: a scheme beside a list"></a></td>
<td align="center"><a href="examples/showcase/slides.pdf"><img src="docs/img/slides-ir.png" width="260" alt="Slide deck: an IR comparison"></a></td>
</tr>
</table>

Each report picks its style from one line of front matter, for example
`pdfmd-options: {kit: 'nulabreport:orgchem'}`. The other kits are `qca`, `genchem`,
`biochem`, `prelab`, `phys` and `pres`. [`examples/`](examples/README.md) has one demo per
feature (spectra, chromatograms, gels, plot kinds, prelabs, split reports). The figures
themselves are drawn by [irspec](https://github.com/aliperdehan/irspec); its
[gallery](https://github.com/aliperdehan/irspec#gallery) shows each figure kind on its own.

## What is in the folder

| | |
|---|---|
| `package/nulabreport.sty`, `package/nulabreport.kit` | the LaTeX package and the pdfmd kit |
| `package/library/` | the shared compound library, bibliography and PubChem tooling |
| `package/metadata/` | report defaults, citation styles and Lua filter |
| `package/assets/`, `package/office/` | logos and Office output templates |
| `templates/preamble.tex` | the report preamble template |
| `templates/` | report starters (CHEM101L, CHEM212L, CHEM220L, CHEM341L, PHYS161), `new-report.sh`, and paste-ready `snippets/` |
| `examples/` | one built demo per feature, with sources in `examples/tex/`; `examples/showcase/` has one dummy report per style |
| `tests/` | Smoke tests, fixtures and sandbox setup |
| `vendor/` | Bundled STIX Two fonts and chemfig |
| `docs/` | the manual: `nulabreport-manual.tex` (start here; build the PDF with `bash docs/build-manual.sh`) |
| `CHANGELOG.md` | Release history |
| `scripts/` | Installation, updates and archives. [`irspec`](https://github.com/aliperdehan/irspec) handles instrument and image processing, including book figure extraction with `irspec palleros`. |

## Install

```bash
bash scripts/install.sh
```

It links the package into `TEXMFHOME` and both CSL styles into pandoc's data
directory. It is safe to run again. You also need pandoc, a TeX Live with `lualatex`, and
the STIX Two and JetBrains Mono fonts.

The package requests `irspec.sty` dated 2026/12/04 or later. Install irspec
and run `irspec tex link`, then check the active copy with
`irspec tex link --status` or `kpsewhich irspec.sty`. Direct LaTeX uses the
TeX search path. With pdfmd 3.34.603 and later, the kit declares
`dependencies: [irspec]` and pdfmd selects among available local copies.
The kit ships unpinned. See the manual for the kit-wide and per-mode pin syntax.

Rebuild v1 reports with the Git tag `v1-final`. See
[Converting an old report](docs/migrating-from-v1.md) to
move a copy to the v2 kit.

**Windows:** run `scripts\install.cmd` in Command Prompt or PowerShell (not
`install.sh`). It tries a symbolic link, then a junction, which needs no
privilege and stays live, and only then a copy, which it says out loud: a copy
does not follow updates, so run `install.cmd` again after each one. Put TeX
Live's `bin\windows` folder on `PATH` first. `install.cmd --uninstall` removes
what it made. The smoke test is a bash script: run it in Git Bash
(`bash tests/smoke-test.sh`).

This repository holds symbolic links (the templates' and `examples/tex/`'s
files). Git on Windows turns them into plain text files unless you first turn
on **Developer Mode** (Settings, System, For developers; on newer builds
Settings, System, Advanced, For developers) and clone with

```
git clone -c core.symlinks=true <url>
```

The smoke test checks the links before building the legacy fixtures.

## Start a report

```bash
bash templates/new-report.sh CHEM212L dummy ~/Downloads/LR7   # or: empty
cd ~/Downloads/LR7
```

`dummy` gives placeholder prose and example constructs. `empty` gives the
headings. Both create `report.md` and `parts/`. The script searches for
`.pdfmd/config.yaml` from the destination through the first folder containing
`.git` or through the filesystem root. If it finds a config, the report inherits
the course settings. Otherwise the script writes both course YAML files under
`.pdfmd/` in the destination. The kit supplies the preamble and shared files.
For a single-file CHEM212L or CHEM220L report, copy `report.md` and the course's
`.pdfmd/` settings, or place `report.md` below a course with those settings.

**CHEM341L.** Copy both files from [the biochemistry starter](templates/CHEM341L/)
into a new report folder. Replace the example front matter, prose and bibliography
with your own. The Markdown selects the `nulabreport:biochem` kit and includes
section hints, a calculation, a captioned table and a citation. From the report
folder, run `pdfmd report.md` for PDF or `pdfmd report.md -o report.docx` for Word.

## Render a report

Go into the report's folder and run `pdfmd`. The folder can hold just
`report.md`, or all of it: metadata, `parts/`, images, CSV tables (which
`pdfmd` turns into markdown tables), TeX schemes, IR spectra. `pdfmd` finds
them itself.

```bash
cd ~/Downloads/LR7
pdfmd                        # builds the report in this folder
pdfmd --open                 # ...and opens the PDF when it is done
pdfmd --no-cache             # a clean build; use it after changing the package
```

**Course configuration.** Put `options: {kit: nulabreport:qca}` in the course folder's
`.pdfmd/config.yaml` and shared author and course metadata in `.pdfmd/metadata.yaml`.
Each report below it can consist of its own `report.md`. `package/nulabreport.kit` supplies
the filter and defaults for `genchem`, `qca`, `orgchem`, `biochem`, `prelab`, `phys` and `pres`.
The format-2 kit supplies the shared bibliography, citation styles and logos through
its resource folders. Its `latex-keys:` and `picture-cache:` blocks also apply when a
report's preamble loads the package directly. Run `pdfmd --kits nulabreport` to inspect the kit. The gallery above was
built with pdfmd 3.35.38. Use the v1 checkout to rebuild existing v1 reports.

All kit modes default to `calc.typeset: display` for calculations. A report
can override the default in its `pdfmd-options.calc` mapping. Use
`pdfmd --doctor report.md` to see local copies that shadow kit files.

**PHYS161.** Start with `bash templates/new-report.sh PHYS161 ./projectile` and build `report.md` through the
`nulabreport:phys` kit. The default `look: latex` uses Latin Modern and article headings. `look: word` uses
a Times face and framed pages. Set it in the front matter or `.pdfmd/metadata.yaml`. Both looks use IEEE and
build to PDF or to Word with `pdfmd report.md --to docx`.

**Slides.** The kit's `pres` mode builds a 16:9 Beamer deck in the reports' look:
`pdfmd slides.md` with `pdfmd-options: {kit: nulabreport:pres}` in its front matter. Start from
`templates/pres/slides.md`; the manual's section "Slides (pres mode)" has the keys (`slidelogo`, `slidelogopos`,
`course`, `instructor`) and the `::: source` block.

A long report in parts can be built one section at a time, which is much
faster while you are writing:

```bash
pdfmd @introduction          # a part, by heading name
pdfmd @20                    # ...or by its number (parts/20-methods.md)
pdfmd @45-60                 # every part numbered 45 to 60
pdfmd --list-parts           # what can be named
```

`@` and `#` mean the same (`pdfmd report#methods` also works); `@` is for shells
that read `#` as a comment. `pdfmd --help` lists the rest (`-w` to rebuild
on every save, `-o` for another output file or format, `--check` to find a
missing image or citation without building).

## Using your own logo and institution name

Put your logo next to `report.md` and add these fields to its front matter.

```yaml
---
title: Laboratory report
logo: my-logo.pdf
logoheight: 0.35in
university: Your University
school: Your School
department: Your Department
---
```

`logo` is relative to the report folder. Use PDF for vector artwork or PNG
for a raster image. `logoheight` sets the running-header logo height. The
cover uses `university` and `school` where the layout has those lines. The
chemistry footer uses `department` and `school`.

These fields follow the selected layout. Chemistry form layouts have no
separate cover, biochemistry has no logo, and slides use their own logo
sizing and NU-specific shield crop. Course-specific footer wording and
Word/Office branding are outside these settings.

The bundled NU logo is the default. Nazarbayev University's name and logo
are not licensed by this repository. See [NOTICE.md](NOTICE.md).

## Calibration curves

With irspec 0.6.5, use `irspec calibrate` to fit the standards and generate a
TeX call, or run `irspec session .` in the report folder to generate a snippet
from a `.vqud` file. With a nulabreport kit selected, put
`\input{calibration_run.tex}` in a ` ```{=latex} ` fence and keep the generated
CSV paths relative to `report.md`.

For a call written in the report, use `\labcalibration[keys][H]{points.csv}{caption}`.
It forwards the supplied coefficients, data and plot options to `\irspeccalibration`.
For the label and cross-reference, see the [session example](examples/tex/calibration-session-demo/report.md).

## Where to read more

- `docs/nulabreport-manual.tex`: every macro, the provenance of the measurements, the traps. Build the PDF with `bash docs/build-manual.sh` (the PDF is not kept in the repository).
- `examples/README.md` and `templates/snippets/README.md`: working code to copy.
- `CHANGELOG.md`: what changed, newest first. The version is in the `\ProvidesPackage` line of `package/nulabreport.sty`.
- `CLAUDE.md`: notes for an AI agent working on the package itself.

Not in the repository: `package/library/pubchem/` data (copyright and size), the reference
PDFs and the departmental `.dotx` the measurements were taken from.

## Licence

`package/nulabreport.sty` is under the LaTeX Project Public License 1.3c or later
(`LICENSE-LPPL-1.3c.txt`); everything else the author wrote (scripts, Lua filters, kit,
templates, examples, tests, documentation) is under the MIT licence (`LICENSE`). Bundled
parts keep their own licences, and the university's name and logo are not licensed here:
see `NOTICE.md`.
