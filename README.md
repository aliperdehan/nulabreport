# nulabreport

A LaTeX package and a pandoc filter that turn a plain `report.md` into a lab
report in the Nazarbayev University Department of Chemistry house style: title
block, header and footer, headings, ruled and booktabs tables, chemicals
table, schemes, IR spectra and chromatograms plotted straight from CSV, and
citations. The PHYS161 kit also provides two physics report looks with IEEE citations.

The reports are built with [`pdfmd`](https://github.com/aliperdehan/pdfmd)
(`pip install pdfmd-cli`), a wrapper around pandoc that finds the metadata,
preamble, filter and a working PDF engine by itself. Use `pdfmd`, never a bare
`pandoc` command: the title-page fields and the rest of the setup are added by
`pdfmd`, and a bare run silently leaves them out.

## What is in the folder

| | |
|---|---|
| `nulabreport.sty`, `nulabreport.lua` | the house style, and the filter that turns markdown tables into house-style tables |
| `chemicals.tex`, `nulab.bib` | the shared compound library and bibliography (add compounds here, never inline in a report) |
| `metadata.yaml`, `nu-labreport.csl`, `ieee.csl` | report defaults and citation styles |
| `templates/preamble.tex` | the report preamble template |
| `templates/` | a blank report skeleton per course (CHEM101L, CHEM212L, CHEM220L, PHYS161), `new-report.sh`, and paste-ready `snippets/` |
| `examples/` | one built demo per feature, with sources in `examples/tex/` |
| `docs/` | `nulabreport-manual.pdf` (start here), `CHANGELOG.md` |
| `tools/`, `scripts/` | IR/GC data helpers (the IR ones now live in [`irspec`](https://github.com/aliperdehan/irspec)), install, update and pack scripts |

## Install

```bash
bash scripts/install.sh
```

It links the package into `TEXMFHOME` and both CSL styles into pandoc's data
directory. It is safe to run again. You also need pandoc, a TeX Live with `lualatex`, and
the STIX Two and JetBrains Mono fonts.

**Windows:** run `scripts\install.cmd` in Command Prompt or PowerShell (not
`install.sh`). It tries a symbolic link, then a junction, which needs no
privilege and stays live, and only then a copy, which it says out loud: a copy
does not follow updates, so run `install.cmd` again after each one. Put TeX
Live's `bin\windows` folder on `PATH` first. `install.cmd --uninstall` removes
what it made. The smoke test is a bash script: run it in Git Bash
(`bash dependencies/smoke-test.sh`).

This repository holds symbolic links (the templates' and `examples/tex/`'s
files). Git on Windows turns them into plain text files unless you first turn
on **Developer Mode** (Settings, System, For developers; on newer builds
Settings, System, Advanced, For developers) and clone with

```
git clone -c core.symlinks=true <url>
```

Without that, parts-mode reports fail at `metadata.yaml`, and the smoke test
stops and says so. `templates/new-report.sh` does not run in Git Bash (it would
copy where it should link); start a Windows report as the manual describes, or
use WSL.

## Start a report

```bash
bash templates/new-report.sh CHEM212L dummy ~/Downloads/LR7   # or: empty
cd ~/Downloads/LR7
```

`dummy` gives placeholder prose and an example of every construct; `empty`
gives the headings only. You get `report.md` (front matter only), `parts/`
(one file per section) and `metadata/` (your `preamble.tex` and links to the
shared files). Prefer a single file? Copy `templates/<COURSE>/report.md`
instead.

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

**A course folder with no `metadata/` (pdfmd 3.31.34 or newer).** `nulabreport.kit` is a pdfmd kit: the package, its
filter and defaults for `genchem`, `qca`, `orgchem`, `biochem`, `prelab`, `phys` and `pres`.
Put `options: {kit: nulabreport:qca}` in the course folder's `.pdfmd/config.yaml` and every report below it needs only
its own `report.md` (what is personal, such as your name, goes in `.pdfmd/metadata.yaml`). `pdfmd --kits nulabreport`
shows it. Nothing has to be installed beyond the package itself, and a folder with its own `metadata/` builds as before.

**PHYS161.** Start with `bash templates/new-report.sh PHYS161 ./projectile` and build `report.md` through the
`nulabreport:phys` kit. The default `look: latex` uses Latin Modern and article headings. `look: word` uses
a Times face and framed pages. Set it in the front matter or `.pdfmd/metadata.yaml`. Both looks use IEEE and
build to PDF (pdfmd 3.32.30+) or `pdfmd report.md --to docx` (pdfmd 3.33.303+).

**Slides (pdfmd 3.34.33 or newer).** The kit's `pres` mode builds a 16:9 Beamer deck in the reports' look:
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

## Where to read more

- `docs/nulabreport-manual.pdf`: every macro, the provenance of the measurements, the traps.
- `examples/README.md` and `templates/snippets/README.md`: working code to copy.
- `docs/CHANGELOG.md`: what changed, newest first. The version is in the `\ProvidesPackage` line of `nulabreport.sty`.
- `CLAUDE.md`: notes for an AI agent working on the package itself.

Not in the repository: `pubchem/` data (copyright and size), the reference
PDFs and the departmental `.dotx` the measurements were taken from.
