# Changelog — nulabreport

The single source of truth for the package's history — the manual no longer
carries its own copy (see v1.21.2 below). Newest first. Versions follow semver:
a **major** bump changes how a report is written, a **minor** bump adds
something, a **patch** bump fixes appearance without changing what you type.

The version string lives in one place, `nulabreport.sty`:

```latex
\ProvidesPackage{nulabreport}[2026/09/05 v1.5.0 NU chemistry lab-report house style]
```

Bump it there and add an entry here in the same commit. `\listfiles` in a test
document prints the version actually being used, which is the quickest way to
check an install is not stale.

---

## v2.3.15 — 2026-12-23

Pre-edit state: commit `a1a78198`. New: `{.wide}` on a table caption
(`Table: Caption. {.wide}`) draws that table at the full text width inside a `multicols`
block. The filter already marked every table between a raw `\begin{multicols}` and
`\end{multicols}` so it was written through `\LabMulticolTable` and shrank to the column
(down to 80%, with no warning for a table that only just fitted, and a package warning in
the raw log only for one that did not). A `{.wide}` table is now written as it would be
outside the block (a `labtabularbt` or `labtabular`, repeating its header across pages),
preceded by the block's `\end{multicols}` and followed by the same `\begin{multicols}{N}`.
`MarkMulticols` keeps the begin text, `Table()` builds the three parts, and a new pass
after `Table` merges neighbours: two wide tables in a row share one break, and a wide
table straight after the begin or straight before the end leaves no empty `multicols`
block (an empty one adds space and an empty box). The reopening repeats `{N}` and the
second optional argument but not the first (the preface is typeset text, usually a
heading, which would print twice); a starred `multicols*` closes and reopens as starred.
Only the `\begin{multicols}{N}` call is repeated: settings typed after it in the begin
fence (`\columnseprule`, `\raggedcolumns`) are local to the block that was closed. The
class is read only inside a block: without `multicols` the output is byte-for-byte the
output without the class, and every table without `.wide` is unchanged (every Markdown
file under tests/, templates/ and examples/, with `{.wide}` stripped out of the sources,
run through the old and the new filter in booktabs and grid, as LaTeX and HTML: identical
output). A begin whose `{N}` the filter cannot read, or a table inside a div with a `lang`
or `dir` attribute (Pandoc wraps those in an environment, which an `\end{multicols}` would
cross), keeps the table in its column and warns on stderr. The class stays in the table's
attributes only for `{.wide}` tables, and is removed again for non-LaTeX writers. Manual:
"A full-width table inside columns" under tables in multiple columns. Tests:
`tests/test_table_wide.py` (18 string-level checks on any OS with Pandoc: both styles, no
multicols, after the block, two in a row, first, last, only wide tables, long caption with
a label, preface, extra content in the begin block, starred, an unreadable begin, Divs
with and without a wrapping attribute, HTML; 14 fail with the old filter), a LuaLaTeX
build in `tests/test_style_regressions.py` (fails with the old filter: the cells hyphenate
in the column), and `bash tests/smoke-test.sh --wide-tables` (booktabs and grid through
pdfmd 3.35.56, LuaLaTeX: two wide tables, a narrow one in its column, a wide one outside
any block; positions read with `pdftotext -bbox`). Tried by hand: LuaLaTeX and XeLaTeX
builds, a 120-row wide table that runs over pages, a wide table in a document without
multicols. Not verified: Windows, a multicols block nested in a box, and a wide table
inside a div that sits first or last in the block (the merge pass only joins neighbours in
the same block list, so an empty block can remain there; a pdfmd `.csv` block with
`{.wide}` inside multicols was built through pdfmd 3.35.56 and works).

Built on 14 December as a local 2.3.11 and renumbered when it was put on top of 2.3.14.

## v2.3.14 — 2026-12-23

Pre-edit state: commit `05266c3`. On TeX Live 2023 both title covers sat higher than on
2026 (CHEM212L by 10.3 pt, PHYS161 by 6.1 pt), so the PHYS161 cover balance check failed
(v2.3.11 item (c)). That kernel left out the line spacing between `\vspace*` at the head of
the page and the first line. The covers now set `\prevdepth` to zero there. First lines then
agree with 2026 (114.72 and 169.11 pt), balance 0.614 against 0.618; positions on 2026 are
unchanged. Still different on 2023: the CHEM212L date lines sit 2.6 pt lower.

## v2.3.13 — 2026-12-23

Pre-edit state: commit `38de6f2`. On TeX Live 2023 (`babel` 24.1) LuaLaTeX stopped at
`babel-bidi-basic.lua:157` whenever `\makebox[..]`, or any repacked box, held a word with a
kern at a hyphen; "side-by-side" in TeX Gyre Termes is one. The bidi pass met shaped text a
second time and read the kern as a letter. This is why the smoke test's plots fixture did not
build there (v2.3.11 item (a) put it down to irspec). The package now sets that kern aside
while `babel` runs, for `babel` older than 2026/11/10. New test
`test_repacked_box_with_kern_at_a_hyphen`, failing before and passing after on Ubuntu 24.04.

## v2.3.12 — 2026-12-23

Pre-edit state: commit `7744d2c`. Two faults in the scheme cache (`--cache-plots`), found by
the smoke test's plot cache check on TeX Live 2023. (1) No scheme was ever left out of the
cache: the verdict `skip` was compared by `\ifx` with a `\newcommand` macro, which is `\long`,
so a scheme in a colour came out black. The black it is tested against was made the same way,
so both are now `\def`. (2) TeX Live 2023's `simplekv` keeps no list of a group's keys, so the
standalone job got empty `\setKV` calls and drew with default spacing. Schemes are now typeset
as ever there, and only cached where the list exists.

## v2.3.11 — 2026-12-21

Pre-edit state: commit `8fe8f94`. Two settings that compared a `\newcommand` macro with
`\ifx` or `\tl_if_eq` failed in the 2023-11-01 LaTeX kernel (TeX Live 2023, Ubuntu 24.04):
`\newcommand` makes the macro `\long`, and that kernel does not count it as equal to the
non-`\long` `\@empty` or to a token list; the 2026-11-01 kernel does. (1) `\Lab@logoFile`
tested `\ifx\LabLogoOverride\@empty`, so the override looked set, its value was empty,
and the page header's `\includegraphics{}` stopped every build at `\end{document}` with
"File `' not found". It now uses `\ifdefempty`. (2) `\__lab_date_prepare:nN` read
`\Lab@datenorm` with `\tl_if_eq:NnTF`, so `datenorm=false`, `long` and `numeric` were all
ignored and every date came out numeric; it now uses `\str_if_eq:onTF`. Found by a full
run on Ubuntu 24.04 (TeX Live 2023, LuaHBTeX 1.17.0, Pandoc 3.15, pdfmd 3.35.87), where
the unit tests failed 21 of 102 and the smoke test failed 8 builds. After the fix the unit
tests fail 1 of 102 and the smoke test 154 ok, 6 failed. A title-page probe with
`datenorm=auto|false|long|numeric`: before the second fix all four print 17.09.2026; after
it `false` prints 17 September 2026 and `long` the long form. New tests `test_default_logo_file_name_is_not_empty` and
`test_datenorm_settings_are_read` in tests/test_style_regressions.py. Not fixed, and not
caused by this package: (a) `\irspectrumpage` and `\labstackpage` (irspec 0.7.4) put no
extra pages out in the 2023-11-01 kernel, with irspec alone too (`test_saved_page_bare_captions`,
the plots fixture and the house-style regressions fail on it; three pages on TeX Live
2026); (b) the CHEM341L starter names `mainfont: "Times New Roman"`, which Ubuntu does not
have and LuaTeX does not take from fontconfig; (c) on TeX Live 2023 the CHEM212L and PHYS161
covers sit 10.3 pt higher than on 2026 (balance 0.583 against 0.530, expected 0.62 within
0.03; Windows with TeX Live 2026: 0.618 and 0.623), cause not found. Not verified: macOS.

## v2.3.10 — 2026-12-14

Pre-edit state: commit `546fcb6`. The `prelab` byline printed "A. Student –" with nothing
after the dash when the document had an author but no `date:`. Cause: Pandoc's LaTeX
template (so pdfmd) writes `\date{}` when there is no `date:`, so `\@date` is set but
empty, and `\LabPrelabTitleBlock` printed the separator unconditionally after the
author. The separator and the date are now printed only when `\@date` is not blank (the
same blank test as the author); with an author and a date the line is unchanged
("A. Student – 15.09.2026"), and with no author nothing prints, as before. A direct
LaTeX document that never sets `\date` still gets `\today`, as the comment in the macro
says. Reproduced through the pinned pdfmd 3.35.51 (`kit: nulabreport:prelab`, author
only: "A. Student –"; after the fix "A. Student"; author and date and neither field
checked too). New test `test_prelab_byline_without_date` in
tests/test_style_regressions.py (direct LuaLaTeX build with `\date{}`, a dated build
and an empty author; skipped without LuaLaTeX and Poppler) fails with the old style and
passes with the new one; `test_multiple_authors` still passes. Not verified: Windows and
other LaTeX distributions (the change is plain `\LabIfSet` use, no engine-specific code).

## v2.3.9f — 2026-12-13

Pre-edit state: commit `a3aa3c7`. GNU cp refused the recursive copy into mono. Copy to a
sibling, remove the parts and move the copy into place. Report staging errors. GNU cp
preserved the inputs and the failure probe exposed stderr. ShellCheck passed with local
notes for intentional patterns. All 16 isolated parts and cache checks passed with pdfmd
3.35.37, including identical extracted text. Git Bash remains unchecked.

## v2.3.9e — 2026-12-13

Pre-edit state: commit `b3d141e`. Font builds differ in how small capitals extract.
Uppercase PDF text failed before and passes now. The string test still rejects a wrong
year or a change of case in the Word header. The Windows font build remains unchecked.

## v2.3.9d — 2026-12-13

Pre-edit state: commit `552af53`. Exercise pdfmd_files directly and launch the fixture
with sys.executable. This keeps the real import trace and avoids unrelated PATH probes. A
simulated executable format error broke the old test. The probe and all three fingerprint
tests passed afterwards. Native Windows remains unchecked.

## v2.3.9c — 2026-12-13

Pre-edit state: commit `71e824b`. The setup script creates font directories under
/usr/local. With Bash present a simulated Windows import previously enabled the test and
now skips it. The stubbed macOS run passed before and after. Native Windows remains
unchecked.

## v2.3.9b — 2026-12-13

Pre-edit state: commit `61b3620`. The packer copies working files verbatim. Write the
expected LF bytes directly in the test fixtures. Simulated CRLF translation caused three
failures before the change and none afterwards. Both link tests also passed on macOS.
Native Windows remains unchecked.

## v2.3.9a — 2026-12-13

Pre-edit state: commit `e0aafa9`. Keep the test definition of \vcenter@text local so the
footer retains the kernel definition. A protected stand-in leaked before and survived
afterwards. The centring test passed both times on LaTeX 2025-11-01. The newer Windows
kernel still needs a rerun.

## v2.3.9 — 2026-12-13

Pre-edit state: commit `09e5c6c`. biochem pages end where their content ends. With
`\flushbottom` a biochem page that ends early (a figure too tall for the room left moves
to the next page) was stretched at the few places that can stretch, so the caption of a
Word-form grid table sat about 1.5 in below its table (the author, showcase Table 1).
biochem now keeps `\raggedbottom`, as the Word forms do and as phys already does; the
other modes stay flush. Found and fixed by the handbook session; checked on the
showcase's biochem report by compiling pdfmd's TeX with the old and the new package and
through the Markdown route with an isolated cache and TEXMFHOME (page 1 pixel-identical
to the fixed direct compile); its full smoke run passed (163 ok). tests/test_biochem_bottom.py
fails before and passes after. Not verified: other kits' layouts (unchanged by
construction: `\ifLab@biochem` only).

## v2.3.8 — 2026-12-13

Pre-edit state: commit `084dbe4`. Skip the sandbox setup test when Bash is absent. With
Bash hidden the test now skips instead of raising FileNotFoundError. With Bash available
the stubbed setup passed.

## v2.3.7 — 2026-12-13

Pre-edit state: commit `1c5d6a4`. Request UTF-8 and Unix line endings from Poppler in the
style tests and decode as UTF-8. The subprocess argument check passed. Native cp1251
remains to be tested.

## v2.3.6 — 2026-12-13

Pre-edit state: commit `2b41953`. Write the sample manual as bytes. Simulated Windows
newline conversion previously changed the PDF fixture and now leaves its contents intact.

## v2.3.5 — 2026-12-13

Pre-edit state: commit `505fdf8`. Pack internal Windows links with extended drive or UNC
paths. Check each hop before comparing resolved paths so links cannot leave the tree and
return. Windows path strings and 11 focused archive tests passed here. Native links await
Windows.

## v2.3.4 — 2026-12-13

Pre-edit state: commit `6f83a93`. Read Poppler output as UTF-8 in the smoke checks. Python
calls now request the same encoding and line endings as the shell wrapper. The argument
and file checks passed. Confirm compound units on a Windows code page.

## v2.3.3 — 2026-12-13

Pre-edit state: commit `dd3ce3e`. Give native TeX a drive path and semicolon in four Git
Bash smoke builds. Stubbed MSYS, MinGW, Cygwin and Unix checks passed. ShellCheck reported
existing findings only. Native TeX awaits Windows.

## v2.3.2 — 2026-12-13

Pre-edit state: commit `8910b77`. Use the host path separator in the house style tests. A
simulated Windows search path now preserves the drive and inherited TEXINPUTS. Native
lookup awaits Windows.

## v2.3.1 — 2026-12-13

Pre-edit state: commit `86fb89a`. Centre tables in multiple columns in text mode when
array no longer supplies a maths context. A text-mode probe reproduced the missing dollar
error and now builds. On LaTeX 2025-11-01 the table matched the original text and 100 dpi
render. The native LaTeX 2026-11-01 test awaits that kernel.

## v2.3.0 — 2026-12-13

Pre-edit state: commit `b2e5d3a`. The pdfmd kit accepts `logo`, `logoheight`, `university`,
`school` and `department`. Use a report-relative logo path for the running header, title
page and slides. Both PHYS161 covers accept the logo. The chemistry title page and
PHYS161 LaTeX cover use the university and school names. The chemistry footer uses the
school and the new `\LabDepartment` field. Slides use the kit's logo placement alone.
The bundled NU artwork stays the default. Header and cover heights remain 0.377 in and
0.88 in, with `logoheight` setting the header height.

The branding regressions fail before and pass after with pdfmd 3.34.643. A bare PDF
logo renders in the cover and header. At 300 dpi a custom PNG measures 0.24 in in the
header with `logoheight: 0.24in`, and 0.88 in on the cover. The CHEM212L dummy and
PHYS161 templates match the baseline byte for byte in `pdftotext -layout` and in all
five 100 dpi page renders. The focused kit and title-page furniture tests pass.

## v2.2.7 — 2026-12-09

Pre-edit state: commit `ea90d72`. The repository history was rewritten before this commit
(the author, D264 and D267): the old textbook and instructor figures, their overlays and
CSVs, every built manual PDF and the machine-notes file are gone from every commit, one
personal path is replaced in an old note, and the hashes below this line are new (the
`Pre-edit state` hashes in this file were mapped to the new commits, so each still names the
commit it named). The manual PDF is no longer tracked: `.gitignore` lists it and
`bash docs/build-manual.sh` builds it. The README, `CLAUDE.md`, the two install scripts, the
style's header and the manual's file list now say the manual is built, not shipped, and
`scripts/pack.py` packs a locally built `docs/nulabreport-manual.pdf` for `--with manual`
although git ignores it (test added: it failed before). The version moves because the
style's header does.

## v2.2.6 — 2026-12-09

Pre-edit state: commit `ba94639`. License the repository by component (the author, D266):
`package/nulabreport.sty` under the LaTeX Project Public License 1.3c or later, with the
notice, the maintenance status (`maintained`) and the current maintainer in its header;
everything else the author wrote under the MIT licence. New files: `LICENSE` (MIT),
`LICENSE-LPPL-1.3c.txt` and `NOTICE.md`, which says which files fall under which licence,
lists the bundled parts that keep their own (STIX Two, chemfig and simplekv, the two CSL
styles) and states that the university's name and logo are not licensed here. The README has
a short Licence section. The package's behaviour does not change; the version moves because
the file's header does. The manual's title page says 2.2.6 and the manual PDF is rebuilt.

## v2.2.5k — 2026-12-09

Pre-edit state: commit `2c6b10b`. Say on the page that the demo pictures are synthetic (the
author). Both demo PDFs now open with a line stating that every picture in them is
synthetic, drawn by `make-images.py` from made-up lines, nothing measured or copied; the
manual says the same in the section on `irspec spectrum`, where its figures come from these
demos. The five manual crops of `spectra-demo.pdf` and both demo PDFs are rebuilt (page counts
unchanged), and so is the manual PDF. Only documentation and its pictures change.

## v2.2.5j — 2026-12-09

Pre-edit state: commit `f0e0591`. Make the digitize demo's four IR pictures look like real
scans (the author: the baselines were too ideal). `make-images.py` adds what an instrument
adds: a slow drift, a baseline that wanders, fringes in the flat region, the CO2 blip near
2350 cm-1, water-vapour jitter where it absorbs, and correlated noise, all seeded. The
printed-style labels now hang under their own troughs. `make.sh` still calibrates all four;
the digitiser finds 11/11 and 7/7 bands on the printed-style plots and 19/20 and 20/21 on the
windows: one labelled shoulder in each (3161 and 3072 cm-1) has no trough of its own and is
reported unresolved, as it can be on a real trace. The pasted peak lists, the overlays, the
CSVs and the demo PDF follow. Only an example changes; nothing under `package/`.

## v2.2.5i — 2026-12-09

Pre-edit state: commit `9988187`. Rebuild the manual's spectra pictures from the synthetic
`spectra-demo` (the author, D263). Its five figures (`docs/figures/spectra-*.pdf`) are crops
of that demo's PDF, so they still showed drawings of the old textbook figures; they are
regenerated from the new one (the 1H crop is shortened to the plot). The captions that named
the book's figure numbers now say what the picture is, and the two example `\labplot`
captions in the manual lose the figure numbers. Rebuild the manual PDF. Only documentation
and its pictures change; nothing under `package/`.

## v2.2.5h — 2026-12-09

Pre-edit state: commit `8dfc663`. Give `examples/tex/spectra-demo` synthetic inputs (the
author, D263), as `digitize-demo` got in v2.2.5g. The five figures it read (a mass spectrum,
three 13C spectra, one 1H spectrum) were copies of a textbook's; `make-images.py` now draws
five pictures from made-up lines in the same clean black-on-white layout: sticks on a
whole-pixel m/z grid; 13C traces with a ruler, a solvent callout, an expansion inset on its
own ruler, and lines that run off the top; a 1H trace with two insets and five integral
curves. `make.sh` draws them first, then runs `irspec spectrum` as before. Every check
passes: 7/7 printed masses, 8/8 and 7/7 shifts within the tolerance, the solvent marked,
five integral curves found, and the integrals read 1.00, 2.00, 3.00, 1.00 and 3.00 H, with J
of the two doublets at 16.2 and 15.9 Hz against the 16 Hz drawn. The demo's text, the table
of multiplets (now against what the picture was drawn with), its README and the demo PDF
follow; `tests/smoke-test.sh` reads the new pictures (the three `irspec spectrum` checks,
the `--tex-out` build and the integral-ink comparison were re-run by hand and pass). The old
pictures, overlays and CSVs leave the repository (the author keeps his copies on disk, listed
in `.gitignore`). Only examples, a test and documentation change; nothing under `package/`.
The manual's figure crops and captions still show the old figures: next.

## v2.2.5g — 2026-12-09

Pre-edit state: commit `d693e4d`. Give `examples/tex/digitize-demo` synthetic inputs (the
author, D263). The four pictures it digitised were copies of a textbook's figures and of
screenshots of the instructor's files; they are replaced by pictures that
`examples/tex/digitize-demo/make-images.py` draws from made-up bands and seeded noise (two
printed-style IR plots, one with the 2:1 scale change and the 0.18 degree tilt, and two
generic spectrometer windows without vendor icons). `make.sh` draws them first, then runs
`irspec digitize convert` as before: all four calibrate and every printed band is found
(11/11, 7/7, 20/20 and 21/21 within 2 cm-1). The demo's text, peak lists, zoom regions and
README follow, the demo PDF is rebuilt, and the old pictures, overlays and CSVs leave the
repository (the author keeps his copies on disk, listed in `.gitignore`). Only examples and
documentation change; nothing under `package/`. `spectra-demo` is next.

## v2.2.5f — 2026-12-08

Pre-edit state: commit `018ad53`. Remove `docs/LESSONS.md` (the v1 debugging history; the
text moves to the maintainer's notes) and its two pointers: `CLAUDE.md` and the manual's
note on table-row macros, which now states the rule without the pointer. Replace an absolute
cloud-storage path in `package/library/pubchem/CLAUDE.md` with the course folder's name. Only
documentation changes; nothing the package loads. Rebuild the manual PDF.

## v2.2.5e — 2026-12-08

Pre-edit state: commit `b07adad`. Tidy the docs folder (the author, D260). Remove
`docs/LOCAL-NOTES.md` (one machine's paths and course settings), `docs/v2-design.md`
(waves 0-3 are merged and tagged `v2.0.0`) and `docs/handoff-to-irspec.md` from the
repository; their text is kept in the maintainer's notes. The only part of the design
file a reader still needs, the steps for converting an old report, becomes
`docs/migrating-from-v1.md`, and the README, `CLAUDE.md` and the manual point there.
What stays open moves into `docs/TODO.md` (the manual rewrite, and what irspec owns).
Rebuild the manual PDF. No change under `package/`.

## v2.2.5d — 2026-12-07

Pre-edit state: commit `95a14cf`. Rebuild the manual PDF for v2.2.5 (kit dependencies,
pins, the shadow diagnostic and the display calculation default). Only the PDF changes.

## v2.2.5c — 2026-12-07

Pre-edit state: commit `092864c`. Let the kit tests copy the package when a local-only
handbook symlink points at a missing file. The two new dependency tests failed with a
copy error in a checkout whose ignored CRC handbook link was dangling; a clean clone and
CI have no such link, so only the live checkout was affected. The copy now skips dangling
links. No package or kit change.

## v2.2.5b — 2026-12-07

Pre-edit state: commit `72f80dc`. Match the pinned pdfmd's diagnostic, which names
`irspec.sty` in an unmet-pin warning. Confirmed the wording with a build probe.

## v2.2.5a — 2026-12-07

Pre-edit state: commit `cb8dbc4`. Document kit dependency selection, root and mode
pins, local shadow diagnostics and the calculation default in the manual. Update the
README and remove the completed TeX dependency resolver item from the to-do list.
Built the 78-page manual in scratch. With pdfmd 3.34.603, 15 existing inputs generated
identical TeX apart from kit-version comments. Report PDF comparisons remain unverified
because the specified frozen irspec tree was unavailable.

## v2.2.5 — 2026-12-07

Pre-edit state: commit `0c2f239`. Set the pdfmd calculation typesetting default to
`display` in every kit mode, including slides (D247). The calculation fixture used to
print a plain line and now generates a displayed formula with the same result. The test
checks all seven modes, the plain pdfmd default and a report's explicit override.

## v2.2.4b — 2026-12-07

Pre-edit state: commit `f9f330d`. Cover pdfmd's D244 kit shadow diagnostics and
`--mute kit-resource-hidden` in the kit tests. The baseline already diagnosed local copies
of the house style and Lua filter. The irspec check gives the local copy a newer date so
the resolver selects it. Remove the completed diagnostic from the to-do list.

## v2.2.4a — 2026-12-07

Pre-edit state: commit `4bc8188`. Add a kit test for D244's root pin and mode override.
The probe rejected both keys before `irspec` was declared and listed both afterwards.
The test builds with a satisfied root pin and checks that an unavailable mode pin warns
and still produces a PDF.

## v2.2.4 — 2026-12-07

Pre-edit state: commit `e8dd219`. Declare `irspec` as a TeX dependency of the PDF kit
so pdfmd 3.34.603 can select a local copy before invoking TeX (D246). The dependency is
unpinned. The pre-edit kit listing omitted the dependency. A kit test checks the declaration
and compares the output of the same report with and without dependency selection.

## v2.2.3d — 2026-12-07

Pre-edit state: commit `16638c5`. Rebuild the manual PDF with the CHEM341L starter text
and tidy docs/TODO.md after the author's answers (decisions D243 and D244): delete the CRC
Handbook item (the package already holds the same text) and the CHEM212L `form` or
`titlepage` question (settled: title page for CHEM212L, form for CHEM220L, both already
how the kit's modes are set), and record the settled irspec pin syntax and the shadowing
diagnostic, both built in pdfmd first. Docs only; no package file changed.

## v2.2.3c — 2026-12-07

Pre-edit state: commit `a72491f`. Add a CHEM341L Markdown starter and a small example
bibliography using the shared structure agreed in D240. The starter selects the biochemistry
kit and includes a hidden calculation, a captioned table and section hints. The smoke test
builds it as PDF and Word with `--chem341l-starter`.

Verified the Word build with pdfmd 3.34.588, the generated TeX and the scratch manual build.
The PDF check was blocked by the missing frozen irspec style. The package files are identical
to the baseline.

## v2.2.3b — 2026-12-07

Pre-edit state: commit `250d2d2`. Rebuild the manual PDF (77 pages) for v2.2.3: the cover now says
version 2.2.3, and the text of the oversized multicolumn tables (v2.2.2) and of caption
citations in compound tables (v2.2.3) is in it. Docs only; no package file changed.

## v2.2.3a — 2026-12-07

Pre-edit state: commit `cadd1de`. With pdfmd 3.34.581 and later the Office route passes the preamble
that a kit generates, so the biochemistry DOCX built from the kit alone now has Arabic
headings, the student ID line and the running head (the cause was in pdfmd, not here). Drop
the `preamble.tex` workaround from the PDF and DOCX parity fixture, which now builds both
formats from the kit alone, and delete the TODO line about the Office unit tests (all 13
pass since v2.2.0f). Update the two older multicolumn smoke checks, which still expected a
plain `tabular`, to the `\LabMulticolTable` wrapper that v2.2.2 writes on purpose. Tests and
docs only; no package file changed. Verified with pdfmd 3.34.588: 81 unit tests OK, the
biochemistry parity section and the quick smoke (127 checks) all passed.

## v2.2.3 — 2026-12-07

Pre-edit state: commit `4486dec`.

- Pass Pandoc citations in `\chemicals`, `\prelabphysical` and `\prelabhazards`
  captions through citeproc in document order, then put the rendered citations back in
  the TeX calls. The surrounding caption stays TeX, including literal punctuation (D240).
- The pinned pdfmd probe printed a literal citation before the change. The smoke fixture
  checks shared numbering, reference entries and literal punctuation in the PDF.
- The unchanged-output gate compared 61 fixture and example pages against main.
  Extracted text and 100 dpi page rasters matched.

## v2.2.2a — 2026-12-07

Pre-edit state: commit `a2c08a8`.

- Update the merged-cell test to find the measured multicolumn table introduced in
  v2.2.2. Verify that no column break is inserted between rows joined by a vertical
  span. Reproduced the stale assertion on v2.2.2 and verified the corrected test there.

## v2.2.2 — 2026-12-06

Pre-edit state: commit `4e0bd07`.

- Fit wide Markdown tables to the current column in `multicols`, with a warning when
  the 80% size floor still leaves an overrun. Split tall tables at row-group boundaries,
  repeat the header and preserve the natural column widths in every part (D239).
- The pinned pdfmd probes reproduced horizontal overrun and lost rows in both styles.
  The new smoke section checks column width and all 140 rows across columns and pages.

## v2.2.1b — 2026-12-06

Pre-edit state: commit `968a2b1`.

- Move the UV-Vis coverage limitation from the to-do list to the irspec handoff (D239).

## v2.2.1a — 2026-12-06

Pre-edit state: commit `fd37bb0`.

- Record the direct-preamble shadowing probe. pdfmd's verbose output identifies the
  local Lua filter and the TeX recorder identifies both local styles. The build
  gives no diagnostic comparing them with the installed copies. Defer that to pdfmd.

## v2.2.1 — 2026-12-06

Pre-edit state: commit `e7bf2de`.

- Give unknown IDs in direct `\chemical`, `\prelabphysicalrow` and `\prelabhazardrow`
  calls the same visible fallback as the list commands. The warning names the ID and
  the command. The dispatcher finishes the check in the first cell before it emits
  either row, and the list commands still check their IDs before the table opens.

## v2.2.0h — 2026-12-06

Pre-edit state: commit `bf868e2`.

- Build one biochemistry fixture as PDF and DOCX and check its title, student ID,
  Arabic section numbers and running head. The PDF uses the kit preamble. For DOCX the
  fixture also supplies the course option in a preamble until pdfmd passes the kit's
  generated preamble to its Office route (D238). Run with `--biochem-parity` or the full
  smoke suite. The cold build exceeded a minute on the test machine.

## v2.2.0g — 2026-12-06

Pre-edit state: commit `79578e6`.

- Skip the gas chromatography, scan, spectrum and TLC test modules when Python cannot find
  irspec. Each reports the discovery command with `PYTHONPATH`. The four modules skip
  without irspec and pass all 23 tests with the frozen checkout. Calibration uses TeX.

## v2.2.0f — 2026-12-06

Pre-edit state: commit `9c1ae36`.

- Run direct-preamble DOCX tests against the checkout's Office profile through an isolated
  TeX tree. pdfmd refused the profile when the harness copied it into the report folder.
  The cover test also checks that the house title page was applied. All 13 tests pass.
- The separate kit-only DOCX probe still receives an empty preamble from pdfmd 3.34.538.
  An explicit report preamble exposes the selected mode and restores its Word layout.

## v2.2.0e — 2026-12-06

Pre-edit state: commit `16c44d5`.

- Add the open finding that ten Office unit tests fail (also on v2.0.1 and later tags) to the
  to-do list, and refresh its audit date. No code changed.

## v2.2.0d — 2026-12-06

Pre-edit state: commit `e522833`.

- Rebuild the manual PDF (77 pages) with docs/build-manual.sh after the calibration chapter
  of 2.2.0b. The full smoke test, run beforehand on pdfmd 3.34.559, passed.

## v2.2.0c — 2026-12-06

Pre-edit state: commit `1bd350c`.

- Compare resolved paths in the calibration test. On macOS the temporary folder is a symlink
  (`/var` points to `/private/var`), TeX records the real path, and the older-style case failed
  although the right file was loaded. No shipped file changed.

## v2.2.0b — 2026-12-06

Pre-edit state: commit `32319a2`.

- Document calibration keys and the pdfmd session workflow. Close the calibration
  TODO now that irspec 0.6.5 supplies the fit and TeX figure, and nulabreport 2.2.0
  supplies the report forwarder and a checked session example.
- The scratch manual builds to 77 pages with no new overfull boxes. The 63 pages
  of existing examples and fixtures match main in extracted text and 100 dpi rasters.

## v2.2.0a — 2026-12-06

Pre-edit state: commit `ca9866a`.

- Add an on-demand Markdown example and a checked snippet for an irspec session
  calibration. Label the figure from the report while keeping the generated TeX
  file available for replacement on a session rerun.

## v2.2.0 — 2026-12-06

Pre-edit state: commit `c213adc`.

- Add `\labcalibration` to forward irspec calibration plots and use the same report
  captions, placement and wrap hook as other plots. If the calibration macro is absent,
  skip the figure and warn once with the irspec version and update command.

## v2.1.5 — 2026-12-05

Pre-edit state: commit `bd4cc57`.

- Drop the v1 fallback to `~/dev/python-projects/pdfmd.py` from `examples/build.sh` and
  `templates/snippets/check.sh` (that path no longer exists; pdfmd is on PATH) and fix the
  comment that pointed at an old CLAUDE.md section. With no pdfmd on PATH the markdown
  demos are skipped and the snippet check stops with "pdfmd not found", as before.

## v2.1.4h — 2026-12-05

Pre-edit state: commit `bca3763`.

- Rebuild the tracked manual PDF and the chromatogram and gel demo PDFs from the sources of
  2.1.2-2.1.4g (manual 76 pages; the troubleshooting page no longer overflows the margin;
  the new installation, Palleros and calibration-curve notes are in). The other example and
  template PDFs were left as they are: their rebuilt text and 100 dpi rasters match.
  Built with pdfmd 3.34.538 and irspec 0.6.1. No source changed.

## v2.1.4g — 2026-12-05

Pre-edit state: commit `3fefd9a`.

- Let the package search-path test ignore Git-ignored local data. The live checkout holds
  the cached PubChem SDS and CRC PDFs (moved under `package/library/pubchem/` in 2.0.1),
  and the test counted each as an unexpected TeX input, so the smoke test failed 148
  subtests at its first step on the author's machine while a clean worktree passed. An
  ignored `.aux`, `.cls`, `.sty` or `.tex` still counts as a candidate. Test only.

## v2.1.4f — 2026-12-05

Pre-edit state: commit `acd2bad`.

- Correct the working guide after a claim-by-claim check against the tree: a literal
  backslash-n in the clean-checkout rule, the irspec requirement (the style asks for
  `irspec.sty` dated 2026/12/04 or later; there is no "0.5.0" rule), the footer gap
  (0.490 in, matching the header; 0.683 in was the original Word value), an unwrapped
  line, and a stray word in the lessons file. Add the rule that pushes, tags and releases
  are the author's. Checked: the pack.py, smoke-test and generator options, the
  installer paths, `irspec tex link --status` and `pdfmd --kits`.

## v2.1.4e — 2026-12-05

Pre-edit state: commit `cbe4d36`.

- Rewrite the working guide around the current v2 layout, course kits, isolated builds and
  irspec ownership. Preserve the historical debugging sessions in docs/LESSONS.md.

## v2.1.4d — 2026-12-05

Pre-edit state: commit `2eec9e5`.

- Rephrase the overflowing troubleshooting paragraphs. Document the planned irspec
  resolver and calibration-curve workflow, and clarify the scaffold options and plot page
  stretch.

## v2.1.4c — 2026-12-05

Pre-edit state: commit `625f31f`.

- Bring the v2 design status up to date with the merged migration and irspec 0.6.x, and
  record the agreed dependency resolver rules alongside the current lookup routes.

## v2.1.4b — 2026-12-05

Pre-edit state: commit `e11cf96`.

- Correct the local plotting references, engine checks and physics starter syntax. Clarify
  how the course settings and irspec style are found.

## v2.1.4a — 2026-12-05

Pre-edit state: commit `85ffd98`.

- Audit the open work against the v2 code and tests. Record the remaining table,
  build-route and irspec dependency work, and remove completed or superseded tasks.

## v2.1.4 — 2026-12-05

Pre-edit state: commit `18139d8`.

- Give both installers the course-kit scaffold recipe. The Windows installer now checks
  for irspec.sty, matching the Unix installer. Describe both routes in the manual.

## v2.1.3 — 2026-12-05

Pre-edit state: commit `d762023`.

- Ship a synthetic PubChem record with the index tooling and verify that build_index.py
  reads it from parsed/ in a fresh copy.

## v2.1.2 — 2026-12-05

Pre-edit state: commit `08ddbfa`.

- Retire the local Palleros extractor now that irspec palleros ships in irspec 0.6.x.
  Update the figure recipes, examples and archive and smoke-test inventories to use
  irspec.

## v2.1.1a — 2026-12-05

- Test only, no package change. `tests/test_style_regressions.py` probed irspec's
  private TeX names from before irspec 0.6.0 (`\Lab@ovpick`, `\Lab@tc`,
  `\Lab@barefootertext`); it now uses the 0.6.0 names (`\irspec@ovpick`,
  `\irspec@tc`, `\irspec@barefootertext`). Run against irspec 0.6.0, the old names
  failed three tests, and the same three fail on v2.0.1. Re-run: both changed tests
  pass.

## v2.1.1 — 2026-12-04

- Add an italic per-row `role` to `\chemical` and `\prelabphysicalrow`. Automatic
  compound tables can omit wholly empty columns, align decimal values and show
  shared units as quantity/unit headings. The three table settings default to off.

## v2.1.0 — 2026-12-04

- Preserve horizontal alignment inside Markdown cells that span rows, including
  cells that also span columns. The smoke test checks grid and pipe tables in
  LaTeX and verifies their native vertical merges in Word.

## v2.0.1 — 2026-12-04

- `scripts/install.sh` and `install.cmd` link `package/` (not the repository root, which
  put tests, examples and docs on TeX's search path), check that LaTeX finds `irspec.sty`
  and point to `templates/new-report.sh` instead of the v1 recipe of copying a preamble and
  linking three files per report.
- `scripts/pack.py` bundles `irspec.sty` in the archive as `package/irspec/irspec.sty`
  (`--irspec FILE`, `--no-irspec`); `PACKED.txt` says which version. A later fetch
  mechanism will pick the newest copy.
- The PubChem data (JSON records, CRC text, safety data sheets) now sits in
  `package/library/pubchem/`, where the lookup scripts expect it; it is not tracked.
- Manual: long inline macro names in the manual may break across lines, which fixes the
  overlong lines of "When something goes wrong" (the worst overran the margin by 71 pt);
  35 smaller overfull boxes of other kinds remain (paths and long names in running text).
- Documentation: `docs/TODO.md`, `docs/LOCAL-NOTES.md`, `CLAUDE.md` and
  `docs/v2-design.md` describe the v2 layout; `CLAUDE.md` says which sections are v1-era.

## v2.0.0 — 2026-12-04

- The house style and kit live under `package/`. New organic and quantitative
  chemistry templates select the kit and inherit course settings.
- The house style loads `irspec.sty` for plots, gels, physical landscape
  pages, plot captions and picture caching. It forwards report plot setup to
  irspec and retains the chemistry-scheme replay. The duplicate plot code,
  standalone excerpt generator and tool forwarders were removed.
- The plot style first shipped in irspec 0.4.x. This release requires irspec
  0.5.0 or later for the separately configurable caption skips and appearance.
- Old reports: rebuild with the Git tag `v1-final`.

## v1.34.11 — 2026-12-02

Render row spans and combined row and column spans in booktabs, ruled-grid,
multicols and slide tables. Keep the columns that follow a merged cell
aligned, honour explicit alignment on column spans, and draw partial grid
rules beside cells that span rows. Longtables keep the rows of a span together.

## v1.34.10 — 2026-12-02

Keep style and archive test builds and smoke-test pass stamps in the
temporary directory. This keeps copied styles and auxiliary files out of
TeX's recursive checkout search path.

## v1.34.9 — 2026-11-25

Balance the PHYS161 LaTeX-look cover instead of fixing its top. v1.34.7 put
the first line at the organic chemistry title page's height, but the physics
block is shorter, so it ended near the middle of the page above a large empty
gap. The space above the block now stretches at 0.31 of the fill before the
dates. On the sample, the gap above the first line is 0.62 of the gap between
the block and the dates, the same as on the CHEM212L title page. The
LaTeX-look DOCX cover moves its top margin to the new first line (169.1 pt;
Word has no stretch). The smoke test compares the two covers' balance instead
of their first lines.

## v1.34.8 — 2026-11-25

Give PHYS161 DOCX covers their own unnumbered section. The Word look uses
Word's vertical centring. The LaTeX look takes its top margin from the PDF's
first-line measurement and keeps both bold dates in an editable floating
table anchored to the bottom margin. Check both sections and the date
placement in the generated DOCX XML.

## v1.34.7 — 2026-11-25

Align the first line of the PHYS161 LaTeX-look PDF cover with the organic
chemistry title page. Share its opening spacer and account for the smaller
article's first-line metrics. The smoke test compares both title pages
within 1 pt and checks the approved Word-look and LaTeX date positions.

## v1.34.6 — 2026-11-25

Clear sample paragraphs and author metadata from the PHYS161 Word reference.
Retain the section properties, fonts and styles used by the office route.

## v1.34.5 — 2026-11-25

Document the PHYS161 kit, its cover fields, both looks and the IEEE
bibliography workflow. Rebuild the manual and update the README mode list.

## v1.34.4 — 2026-11-25

Build both PHYS161 looks from a synthetic projectile-motion report in the
smoke test. Check the rendered PDF and DOCX covers, fonts, numbering,
frame and IEEE references. Match upright maths text to the selected face.

## v1.34.3 — 2026-11-25

Add the PHYS161 Markdown template and teach `templates/new-report.sh` to
start it. The report skeleton follows the marking rubric and marks where to
put the IEEE references and raw data.

## v1.34.2 — 2026-11-25

The PHYS161 office route reads the same look and cover fields as the PDF.
Its derived Word reference uses Times New Roman and a page frame for the
Word look, and Latin Modern Roman with a Times New Roman fallback for LaTeX.

## v1.34.1 — 2026-11-25

Add the PHYS161 kit and its IEEE defaults. Both looks use the physics cover
fields and plain page numbers. The default LaTeX look uses Latin Modern,
numbered article headings and section-numbered equations. The Word look uses
TeX Gyre Termes and a thin page frame. Set `look` in front matter or folder
metadata.

## v1.34.0 — 2026-11-25

Bundle the unchanged IEEE Reference Guide CSL (11.29.2023, CC BY-SA 3.0).
The installers register both citation styles, and the prelab continues to
select IEEE. The packer and release updater already include root package files.

## v1.33.3 — 2026-11-24

Pre-edit state: commit `82a5c81`. **A slide's hazard table is set in `\footnotesize`.**
- A hazard field is a whole GHS sentence, not a word, so at the frame's own 10.95 pt the
  table outgrew the slide: measured on the cetirizine deck, six compounds ran about 3.5
  rows past the bottom row and four about 1.5. At `\footnotesize` five fit with the source
  line in place. This is the one place the slide hazard table departs from the Markdown
  slide tables of `table_slide`.
- The manual's slide section now names the limit, so a longer list goes on two slides.
- Reports cannot change: the renderer is inside the `pres` branch, which a report never reads.

## v1.33.2 — 2026-11-24

**Slides: `\prelabhazards{keys}{caption}` reads the shared compound library.**
- **Kit and template:** `nulabreport:pres` loads `chemicals.tex`, and the template
  includes a hazards slide. A key can carry a bracketed form, as in a report, and an
  unknown key gives the shared warning.
- **The look (§2b):** a booktabs `tabular` with Compound, Flammability and Hazards, and an
  italic, unnumbered caption above it. The table uses `\labfit` and the layout of the
  Markdown slide tables, with the column proportions from the report hazards table.
- **Measured on the template’s Markdown table:** 10.95 pt type, 6 pt column padding, a 3
  pt caption skip and 0.876/0.548 pt booktabs rules. The hazards table inherits those
  settings.
- **Checks:** the template builds to six pages, with the library’s values on page 5. The
  five-page orgchem sample has identical layout text and 150 dpi renders. The manual’s
  slides section includes the new call.

## v1.33.1 — 2026-11-24

**Compound declarations and lookup load before the report layout.**
- The library fields, `\DeclareChemical` and the key-list collector with its
  unknown-compound warning move unchanged from §10 to §2a. §10 still renders the report
  tables.
- **Checks:** The five-page orgchem smoke sample has identical layout text and 150 dpi
  renders before and after.

## v1.33.0 — 2026-11-24

**Slides: `pdfmd slides.md` builds a 16:9 Beamer deck in the reports' look.**
- **Kit mode:** `nulabreport:pres` (aliases `slides`, `nulabpres`) sets everything a deck needs in its own `metadata:`:
  - Beamer, 16:9, 11 pt, top-aligned frames, lualatex, presentation on;
  - STIX Two, the house CSL and `nulab.bib`;
  - `nulab-slides: true` for the filter.
  The mode needs pdfmd 3.34.33, which takes `presentation` from a kit mode and no longer escapes raw LaTeX groups or
  adds a page margin under Beamer. The report modes still need only 3.31.34.
- **Template:** `templates/pres/slides.md`; the manual has a section "Slides (pres mode)".

**The look (§2b of the `.sty`, read only under the `pres` option):**
- Black on white, with `nuirred` (B03A2E, the same value as §15; the smoke test compares
  the two) only for links and citations. Bold `\large` frame titles, round bullets, 0.7 cm
  side margins.
- **Bottom row** on every slide but the title: the NU logo, the slide's source line and a
  black badge with the slide number. The row is drawn on the page and is exactly as tall
  as two lines of the `\footnotesize` source, measured from the font, so the logo, the
  badge and a two-line source share their top and bottom edges.
- **The logo is adjustable:**
  - `slidelogo:` `full`, `shield` (cropped from the same file at 0.8112 of its width) or `none`;
  - `slidelogopos:` `bottom-left`, `bottom-right`, `top-right` (beside the frame title) or `top-left` (above it, so the
    logo, the title and the text share one left edge);
  - also as `\labsetup` keys and pdfmd `latex-keys`;
  - with the shield, the badge is as wide as the shield.
- **Title slide:** the logo, the title and subtitle between two rules, "Student:" and the
  author, the `course` · `instructor` line when either is set, and the date at the foot.
  There is no university-name line, since the logo carries it. The space left over goes
  1:2 above the logo and above the date.
- **Commands:** `\LabSlideSource{...}` (a longer source than two lines warns, naming the
  slide) and `\labfit{...}` (shrinks to the line only when wider).

**Filter, Beamer with `nulab-slides` only:**
- `::: source` becomes `\LabSlideSource`.
- A table becomes a booktabs `tabular` inside `\labfit`: bold header, italic caption
  above, unnumbered, columns from the dash widths or the alignment. A `longtable` cannot
  sit in a frame.
- The slide branch loads booktabs itself, because Pandoc loads it only for documents that
  still have tables.
- An HTML block (`<!-- ... -->`) is dropped. Beamer prints nothing for it, but one placed
  before the first `#` heading still opened an empty frame: the template's own comment
  did, and the smoke test caught it.

**Measured on the way:**
- In a `[t]` frame a `\vfill` only shares Beamer's own bottom fill, so the title slide
  uses `plus 1filll`.
- Beamer adds 4 pt to the footline box: `\footheight` was 28.2 pt for a 0.85 cm box.
- Pandoc's template sets its link colours after the package, so the deck sets them
  `\AtBeginDocument`, as the reports do.

**Checks:**
- A 13-page probe deck built in all 9 logo settings. The author's first review (title
  block too high, bottom row not lining up, title pushed right by a top-left logo) is what
  shaped the row, the top-left position and the title slide's spacing.
- A filter test deck covers a pipe table, a table with over-wide dash widths, a captioned
  table, a source frame followed by one without, a four-line source (the warning fires)
  and `slide-notes: show`.
- LR9-10, LR8 and the smoke sample are still pixel-identical to the v1.32.4 baselines.
- `smoke-test.sh --quick` builds the template (5 pages, Bold embedded, the reference
  listed, no `longtable`).

## v1.32.5 — 2026-11-24

**Units and chemistry load before the report layout.** siunitx with the house
units (from §9) and mhchem, chemmacros and chemfig with the scheme-arrow hook
(from §11) now sit in a new §2a, right after the fonts, colours, logo and
`\labsetup`. The code is unchanged, in the same order relative to itself and
to the fonts chemfig measures. The `\makeatletter`/`\makeatother` pair around
the arrow hook is gone: @ is already a letter at that point, and the
`\makeatother` would have switched it off for §3 on.

**A `pres` option for slides (no look yet).** `\usepackage[pres]{nulabreport}`
under Beamer reads §0 to §2a and stops at §2b, so a deck shares the house
fonts, colours, logo, units and chemistry without the report page layout.
Without Beamer it is an error. Under `pres`, xcolor is required without
`[table]`, because Beamer has already loaded it. The slide look and the kit
mode `nulabreport:pres` follow in v1.33.0.

**Kit:** `\input{chemicals}` moved from the kit-wide `latex:` to the first line
of each report mode's `latex:`. pdfmd writes kit-wide lines first, so the order
is unchanged. The library needs report macros, which a deck does not load.

**Checks:**

- LR9-10 (19 pages), LR8 (16) and the smoke sample (5) were built with pdfmd
  3.34.33 before and after the change and rendered at 150 dpi; every page is
  identical. Two builds before the change were already identical, so the
  comparison is deterministic.
- `smoke-test.sh --quick` passes on all three engines.
- A one-frame Beamer deck with `[pres]` builds with `\ce`, `\SI` and `\chemfig`.

## v1.32.4 — 2026-11-17

**Biochem Word reports carry the PDF's running head.** The office profile sets
`nulab-running-head` before removing the form's title metadata: `course:` (else
CHEM341L), followed by `term:` or the term derived from `performed:` (else
`date:`). Its date parser follows `\Lab@termfrom`, including date lists/ranges,
the first date deciding, May 20 / August 5 / December 26 boundaries and the
next Spring year in late December. An unreadable date warns and leaves just
the course, as in the PDF.

The biochem option selects `office/nulabreport-biochem-reference.dotx`, generated
by `scripts/make-biochem-reference.py` from the departmental reference: only
`word/header1.xml` differs; every other part is byte-identical. Its placeholder
is filled from the profile's metadata by pdfmd's office `replace:` expansion.
The header is flush right, 14 pt, bold italic, naming `headfont:` or Algerian
by default (Word supplies font substitution when unavailable). Orgchem and
genchem retain the original logo header; `NULAB-KICKER` remains footer wording.
This needs a pdfmd release with metadata expansion in office replacement values.

**Checks:** the office regression suite uses this checkout's staged package and
office files with the development pdfmd launcher. Built Word header XML checks
cover explicit term, performed/date fallback, custom course and font, XML
escaping, alignment and size; orgchem/genchem headers match the original bytes.
The date probe covers the LaTeX smoke test's spellings, month ends and seven days
either side of all three term boundaries. The template generator reproduces
the variant byte-for-byte. Full smoke testing and irspec fallback regeneration
remain for review; no PDF layout code changed.

## v1.32.3 — 2026-11-15

**GC regressions follow irspec 0.3.4's repeated-run policy.**
`dependencies/test_gc_tool.py` now checks which implementation `import gc_tool`
returned. With `irspec.gc_tool`, two paths to the same RAW file share a stem;
batch entries reuse one archival/full-plain CSV pair, including a full run plus
one crop. Two crops of that same file must fail with "has two crop entries"
before reading data or writing output. The new checks assert both markdown
references, the output filenames and that the shared pair is written only once.
The existing distinct-input collision checks remain unchanged.

Without irspec, the preserved copy's original repeated-file refusal is still
asserted; the two new batch checks skip with an explicit reason because that
copy predates irspec 0.3.4. **Checks:** direct `python3` runs of the GC suite with
irspec 0.3.12 on `PYTHONPATH` pass all 10 tests; with no irspec importable,
eight pass and those two skip. `git diff --check` passes. This test-only change
needs no additional LaTeX rendering check; the full smoke run, manual PDF rebuild
and fallback-style regeneration remain for review.

## v1.32.2 — 2026-11-15

**Spectrum digitization, TLC, gel and scan tools forward to irspec.**
`tools/spectrum_digitize.py`, `tools/tlc_contour.py`, `tools/gel_tool.py` and
`tools/scan_clean.py` now load the same-named irspec modules (`irspec spectrum`,
`tlc`, `gel`, `scan`), following v1.32.1's forwarders. The originals were moved with
`git mv` into `tools/_superseded/`, byte for byte. Old commands and imports use
irspec when installed or on `PYTHONPATH`; otherwise they use the preserved copy
with one note on stderr. Imports return the implementation module, including
private helpers; the preserved spectrum digitizer still imports its sibling
`ir_digitize` helpers. `tools/CLAUDE.md` lists all fifteen moved tools and the new
implementation locations beside each tool's usage notes.

**Regression checks follow both routes.** The spectrum tests invoke the public
forwarding script for CLI checks: irspec's module file has a relative import and
cannot be run as a standalone script. Scan smoke checks ignore only the exact
fallback note when checking for no warnings. The forwarding section adds the four
CLI comparisons and implementation imports; the preserved scan module exposes
`process`, with its CLI in the main guard rather than a `main` function.

**Checks.** With irspec 0.3.12 on `PYTHONPATH` and separately with no irspec
importable: all 13 spectrum/TLC/scan regression tests pass, as do the extracted
forwarding section (23 checks), scan checks and Python-only gel checks (both
synthetic orientations, planted masses within 1 %). The real MS and 13C figure
checks, floating-integral check, and 1H integral values/five curve CSV segments
pass through both routes. All four originals match their pre-change git blobs;
CLI and import stderr contain exactly the fallback note without irspec and are
empty with it. `bash -n` passes and ShellCheck adds no diagnostics. No regression
needs an unavailable module-level name. LaTeX rendering checks (including
`\gelfigure`, NMR insets and drawn integral curves), the manual PDF rebuild and
irspec fallback-style regeneration remain for review outside the sandbox.

## v1.32.1 — 2026-11-14

**GC and UV-Vis tools forward to irspec, as the eight IR tools already do.**
`tools/gc_tool.py` and `tools/vspd_tool.py` now load `irspec.gc_tool` (`irspec gc`,
irspec 0.3.0) and `irspec.vspd_tool` (`irspec vspd`, 0.2.3); `tools/parse_vqud.py`
loads `irspec.vqud_tool` (`irspec vqud`, 0.2.3). The module name and the old filename
are separate in the forwarders so the renamed quantitation reader keeps its old path.
The implementations were moved with `git mv` to `tools/_superseded/`, byte for byte.
Old command lines and imports use irspec when installed or on `PYTHONPATH`; otherwise
they load the preserved copy with one note on stderr. Imports return the implementation
module itself, including private helpers. `tools/CLAUDE.md` lists all eleven moved tools
and names the implementation beside each newly moved tool's usage notes.

**Checks.** In scratch copies of `tools/`, with `PYTHONPATH` pointing to irspec's source
and, separately, to an empty folder (confirmed no irspec importable): all three imports
resolve to the expected implementation and the fallback note names the original file;
all three preserved originals match their pre-change git blobs. Both routes match exit
status, stdout, stderr apart from the note, and every generated file on 27 commands:
18 GC cases from irspec's recorded fixtures on `gc_lab4.RAW`, seven spectrum commands
on `uvvis.vspd` (including successful and failed `verify`), and quantitation `info` and
five-CSV export on `quant_510nm.vqud`. The eight synthetic GC regression tests pass
through each route. The smoke test's forwarding section now checks all eleven CLI
paths and the three new imports (15 checks, passed through each route); the renamed
module is mapped explicitly. `bash -n` passes; ShellCheck reports only its three
pre-existing warnings. The GC regression `test_the_same_file_twice_is_refused` remains
unchanged: irspec's planned acceptance of duplicate RAW inputs will need that assertion
reviewed. Written as v1.31.40 and renumbered after v1.32.0. Reviewed outside the sandbox:
`smoke-test.sh --quick` passes but for the irspec excerpt check, which this version's
regeneration of irspec's fallback style answers.

## v1.32.0 — 2026-11-14

**A table beside a side figure waits for the next paragraph; a split grid table keeps two
rows on each page; a heading above a grid table moves with it (CHEM341L Lab 5).** Minor:
it adds `\labsetup{sidewait}` and the `{.here}` caption class. All three chosen by the
author after v1.31.39.

- **A markdown table waits one paragraph beside a hanging side figure.** v1.31.39 set such a table below
  the figure and left the lines beside the figure blank (7 on Lab 5). Now the table is held back and the
  next paragraph fills them, as a LaTeX float is held back while the text after it is set, but for one
  paragraph only: the package keeps things in the order they are written (the LR3 `\irspectrum` note on
  floats that drifted). Lab 5: "A straight line of log10(MW)..." beside the gel, Table 3 under it, the
  result of moving that paragraph by hand. `nulabreport.lua` writes each table as `\LabDefer{...}`, which
  runs it at once unless a wrap is pending (or a table is already waiting), else queues it.
  - **When it is placed:** at the end of the next paragraph. The `\par` that wrapfig installs while it
    wraps (`\WF@mypar`) is wrapped to flush the queue after a paragraph that really ended (horizontal
    mode). If the wrap is still pending there, the table goes below the figure as in v1.31.39.
  - **What stops the wait:** the filter writes `\LabFlushDeferred` before a heading, list, raw block,
    figure ... that follows a waiting table at the top level. `\LabEndWrap` (the table environments, the
    `[H]` figures), `\clearpage` and the end of the document flush the queue too, so tables keep their
    order. Two tables in a row wait together.
  - **What does not wait:** `{.here}` on a table's caption, `\labsetup{sidewait=false}`, and the `[H]`
    plots and `\gelfigure[place=full]`, whose settings are read when they are drawn (holding one back could
    draw it with another call's): they go below the figure as before.
  - Checked that it does nothing without a side figure: the 17 demos and four real reports (CHEM220L LR3,
    LR4, LR5, genchem; CHEM341L Lab 4, biochem) render pixel-identical to v1.31.39.
- **A grid table split across pages leaves at least two rows on each page.** Lab 5's Table
  1 left TEMED alone on page 2; it now splits 4 + 2. longtable puts a page-break point
  after every `\hline` (the `\penalty-\@lowpenalty` in the `\noalign` after its rule),
  which `\\*` cannot stop: booktabs rows can be held together that way, grid rows could
  not. New `\LabHlineNobreak`: an `\hline` with `\@lowpenalty` set to -10000 around it, so
  that penalty is +10000 (set back after; tested by forcing a 6-row table across a page
  break at five positions: with it all rows move together, without it the table splits
  anywhere from 5 + 1 to 1 + 5). The filter ends the second-to-last row with it and the
  first row with `\LabHlineNobreakFirst`, which is a plain `\hline` right after a heading
  (see the next item); a table of three rows or fewer moves whole. On a grid table's
  caption, `{.keep}` / `{keep=N}` keep it whole and `{.nokeep}` lets it break anywhere, as
  before; `tablekeep:` stays a booktabs setting.
- **A heading directly above a grid table moves to the next page with it.** longtable
  starts a table on a new page when its header and first row do not fit (a forced
  `\vfil\break` in `\LT@start`), and the heading above it stays behind. In Lab 5 this
  happened once page 2 held one more row of Table 1: "3. Observations and results" and
  "3.1 Observations for each step" were left at the bottom of page 2 and Table 2 began
  page 3. It cannot be undone once the heading is on the page, and a break before the
  heading while longtable's output routine is active would print the table's header above
  the heading, so it is decided before: the filter writes `\LabTableNeed{k}{...}` in front
  of the k headings, which sets the table's header and first row as a plain `tabular` (the
  grid's font, padding, widths), measures it, and ends the page before the headings when
  it, the table skips and 2\baselineskip for each heading do not fit (needspace's rule).
  The first row is not tied to the second right after a heading, so this piece stays
  small. Booktabs tables can still leave a heading behind (`docs/TODO.md`).
- **Checks.** Smoke test, new section "tables beside a side figure, grid table rows and
  headings": the waiting table comes after the next paragraph and before a heading; a
  6-row grid table pushed down the page at six positions never leaves a row alone;
  headings move with a grid table at those positions and stay when there is room. Each
  fails on v1.31.39's files, and the heading stop also fails with the filter's stop pass
  removed. irspec excerpt regenerated (header only).

## v1.31.39 — 2026-11-13

**A table or `[H]` figure after a side figure starts below it, and a grid table split
across pages keeps the rule above its repeated header (CHEM341L Lab 5).** Both seen by the
author on the Lab 5 report.

- **A side figure taller than the prose beside it.** wrapfig narrows only paragraphs (it
  sets their `\parshape`); the figure itself is a box with no height. So a full-width
  block that came while lines of the wrap were still left was set straight across the
  figure. On Lab 5 the nine lines beside the `\gelfigure` ran out first: Table 3 printed
  over the gel's lower bands and its caption, and the paragraph after the table was still
  wrapped, stopping at the figure's edge with nothing beside it. New `\LabEndWrap`: when a
  wrap is pending it skips the lines the figure still needs (wrapfig's own count,
  `\c@WF@wrappedlines`, less one), ends the wrap, and warns in the LaTeX log ("A table or
  figure comes n lines before the side figure beside the text ends ..."; 7 lines on Lab 5;
  pdfmd prints no package warnings, so it shows only in a direct LaTeX build). It runs
  from the `env/<name>/before` hooks of `labtable`, `labtabular`, `labtabularbt`,
  `chemicalstable`, the two prelab tables and `longtable`, which come before `\begin`
  opens the environment's group (`\WF@finale`'s resets are local, and undone at the
  group's end they left the wrap half-ended), and before the `[H]` figures:
  `\Lab@placeplot` (`\labplot`, `\irspectrum`, `\chromatogram`), `\LabScanFigure`,
  `\gelfigure[place=full]`. On Lab 5 Table 3 now starts 38 pt below the Figure 1 caption
  (16 pt is the usual gap between text and a table; the rest is wrapfig's own clearance,
  the point where text would go full width again) and the paragraph after it is full
  width. The lines beside the lower half of the gel are blank; prose moved above the table
  would fill them. Left as before: a side figure not yet placed (no paragraph between it
  and the table), floats that are not `[H]` (a pandoc image is `htbp`), and headings,
  which are paragraphs and wrap.
- **A split grid table.** `table_grid()` in `nulabreport.lua` repeated the header row for
  `\endhead` without a rule above it. The first page's top rule is the `\hline` that
  `labtabular` writes after `\begin{longtable}`, so it belonged to that page only, and
  every later page began with the header's text and no top border (Lab 5 Tables 1 and 2;
  genchem's grid tables the same). The repeated head now starts with `\hline`, as the
  Chemicals table's (`\hline \LabChemHeader \endhead`) and the booktabs path's `\toprule`
  already did, and as Word's "repeat as header row" does.
- **`examples/build.sh`** runs pdfmd with `--no-backup --no-stamp`. pdfmd's folder for them is
  `.backups/` now (one in each folder of a report in parts); the cleanup, written for `backup/`,
  missed it, and a full rebuild left four inside the package folder, on TeX's search path. The
  PDFs are the same (compared page by page).
- **Checks.** Smoke test, new section "side figure before a table; split grid table": a
  table and an `[H]` scan after side figures taller than their prose start below them, the
  prose after the table reaches past the figure's edge, the log has both warnings, and a
  70-row grid table's page-2 header has a rule in the 15 pt above it (pdfplumber). All
  three fail on v1.31.38's files. That section and the `\gelfigure` one build with
  `TEXINPUTS=$WORK:`: from a subfolder TeX otherwise read the installed package, not the
  copy under test. `dependencies/setup-sandbox.sh` installs pdfplumber, and scipy, which
  `gel_tool.py` has needed since v1.31.38. Unchanged where no wrap is pending: of the 17
  demos, all but `gel-demo` render pixel-identical to v1.31.38's. In `gel-demo` the
  `place=full` figure moves down below Figure 2, a side figure still hanging beside the
  heading above it.

## v1.31.38 — 2026-11-13

**`\gelfigure` and `tools/gel_tool.py`: an SDS-PAGE gel photo, its bands and their masses
(CHEM341L Lab 5).** A patch bump at the author's request ("build it under the current 1.31"),
although it adds a macro and a tool.

`tools/gel_tool.py` (Pillow, numpy, scipy) takes a phone photo of a gel and one JSON config
and writes everything from it: `all`, or a stage (`straighten`, `lanes`, `bands`, `calibrate`,
`figure`). It proposes what is missing on the first run (the gel's corners, the ladder
assignment) into the config, to be checked on `preview_grid.png` and `check.png`. The module
docstring is its manual, with what was measured on the Lab 5 photo. The rules came from that
photo, each after the obvious one failed on it:

- Corners: the top edge is the bottoms of the wells. Hole filling took it 45 px up onto the comb
  fingers, which had flopped over and closed the wells.
- Lanes: the 98th percentile of each column's OD, not the mean (a lane with one band was missed),
  fitted to a lattice so empty lanes keep their numbers (lane 3, creatine, is blank).
- Front and origin: not straight across the gel (15-18 px higher over lanes 1-5 than over 6-10),
  so each lane's front is read in the empty gaps beside it, and its origin is a measured run
  (484 px, IQR 478-487 over 680 band-free columns) above it. A warning when that spread is wide.
- Background: from the same gaps, with the front closed over. Dividing the front out carved the
  ladder's 25 kDa band, which runs on the front line, into two false peaks.
- Ladder: assigned by position, not peak number, and anchored on the 75 and 25 kDa reference bands
  found in the blue channel (blue OD 0.40 and 0.68 against <= 0.12 for every Coomassie-blue band).
- Fit: linear, quadratic or point-to-point; all three printed, as on Lab 5 the straight line bows
  (residuals -22 to +22 %, r^2 0.968; quadratic 0.987).
- Figure: a 256-colour palette PNG within a size budget (fewer colours merged the near-black
  reference bands into the blue ones), and `gel_labels.csv`, positions as fractions of the image.

`\gelfigure[keys]{image}{caption}` draws that image with the lane numbers, the ladder's masses
(left of the image, or right for a ladder in the last lane) and a unit heading in the document's
font, every position read from the label file. Crowded masses are pushed apart with leaders.
`place=r|l|R|L` wraps it like `sidefigure` (built in a box inside a group, the wrapfigure opened
after it, as wrapfig needs); `place=full` centres it across the column. A missing label file
gives the bare image and a warning. Checked in biochem mode through `pdfmd`.

Verified: on the Lab 5 photo the ladder's nine bands 245-25 kDa are found and assigned. The other
pair's gel on the same photo (a cross-check, not report data; its origin set by hand) gives the
clean bands within 0.2-1.8 % of Ali's. `examples/gel-demo/` (new; `make.sh`, `make_gel.py`) draws
a synthetic gel with every band on one line, and the tool gives its masses back within 0.22 %. The
smoke test's new section runs it plain and mirrored and builds the three placements and a missing
label file: lanes 1, 2, 4, 5 numbered, the ladder assigned, masses within 1 %, marks on the right
side for the mirrored gel, all 45 labels typeset, each caption on its side, the missing file only
a warning. Manual: "Gel photos: \gelfigure" (with a crop of the demo), a Tools subsection, the
command table; `tools/CLAUDE.md` has the tool's entry; irspec's excerpt regenerated.

## v1.31.37 — 2026-11-12

**N6.2: shared archives include the real files behind internal symlinks.**
`scripts/pack.py` used to drop every link, including the examples' metadata,
bibliography, Lua filter and the split-report demo's `tex` directory, leaving
its `\input{tex/scheme-demo.tex}` without a source. The default now materialises
internal file and directory targets. `--keep-symlinks` stores relative Unix
symlink entries instead, including their packable targets even from unselected
groups; absolute internal links become relative. Each link hop is checked
before following it: outside targets, broken links and excluded targets are
refused with a named diagnostic before opening the archive. Directory targets
use git's file list, so ignored data and backups remain excluded; directory
cycles cannot recurse indefinitely.

The usage text and manual explain both modes. `dependencies/test_pack.py`, also
run by the smoke test, checks the real examples' archived dependencies, both
modes, link chains, directory targets and refusals, and builds the extracted
split-report example through `pdfmd --no-cache` with the archive's own package,
filter and bibliography. The missing-source regression fails with the previous
packer. No threshold added. The manual's version snapshot and PDF are updated.

## v1.31.36 — 2026-11-12

**Manual: how `.odt` output is made (N3.1, decision 50; docs only).** The
Word/OpenDocument section of `docs/nulabreport-manual.tex` gains an "OpenDocument"
paragraph: an `.odt` goes through LibreOffice (pdfmd builds the `.docx` and converts it,
which keeps the cover and the form; a pdfmd release that does this is needed); without
LibreOffice pdfmd falls back to Pandoc's own `.odt` with a warning, a plainer file with no
cover or form; `.docx` is the full Office output. No code changed; the Lua profile does
not try to rebuild the cover for ODF. The manual's PDF was not rebuilt in this commit.

## v1.31.35 — 2026-11-12

**N3.6: a short grid table with explicit widths fills the text width.** Pandoc measures a
grid table's column widths against the 72-column default, so `+-------+-------+` arrives
as two 0.1111 columns; `colspec` in `nulabreport.lua` used them as they were and the table
took a quarter of the line, squeezing its cells. When every column has a width, `colspec`
now scales them to sum to 1 (the whole `\LabTblW`) and keeps their proportions; with only
some columns given, the rest are still sized from what is left, as before. Pipe tables and
the widths pdfmd's own table-width filter writes already sum to 1 and are unchanged. The
case shows when pdfmd leaves the source's widths alone
(`pdfmd-options: column-widths: keep`), which is how the tests in
`dependencies/test_office_lua.py` build it (a real pdfmd build to `.tex`): the two columns
read 0.2222 each before the change and 0.5 after it, and a 7:11 grid keeps its ratio. No
threshold added.

## v1.31.34 — 2026-11-12

**N3.5: the `unknowns` alias reaches the Word cover.** A title-page report with
`unknowns: "12, 34"` lost the unknown-sample line, because the Office cover read only
`unknown`. `nulabreport-pdfmd.yaml` maps both spellings to `\LabUnknown`, `unknowns` after
`unknown`, so the later one wins when both are non-empty; the cover in
`office/nulabreport-office.lua` now reads `unknowns` first and falls back to `unknown`,
the same precedence. Tests in `dependencies/test_office_lua.py` (alias alone, `unknown`
alone, both) fail before the change and pass after it; each builds a cover and takes about
a minute. No threshold added.

## v1.31.33 — 2026-11-12

**N3.4: author lists keep their separators in the Word form and cover.**
`author: [Alice, Bob]` printed "AliceBob": Pandoc hands a metadata list to a Lua filter as
a plain `List`, which has no `.t == "MetaList"`, so `meta_list` never took its list branch
and `stringify` joined the entries. `meta_list` in `office/nulabreport-office.lua` now
also recognises `pandoc.utils.type(value) == "List"`; the form joins the authors with ", "
(the separator of the LaTeX form since v1.31.x), the cover and the biochem line take them
one by one. Two tests in `dependencies/test_office_lua.py` (form and cover) fail before
the change and pass after it. The cover test needs LaTeX for the logo fragment and takes
about 40 s.

## v1.31.32 — 2026-11-12

**N3.3: the Word rendering follows the `biochem` layout.** With `[biochem]` the Office
profile fell through to the generic experiment form (no student ID, an Experiment No. and
a Title row) and gave every heading a Roman numeral, so `# 1. Introduction` read "I. 1.
INTRODUCTION". `office/nulabreport-office.lua` now has `biochem_form` (a centred bold
underlined title, the subtitle under it, one line "Name: ... ID: ..." with the ID at a tab
stop at `\LabBiochemIDpos` (0.63) of the text width, "Date performed" when `performed:` is
set, and a rule under the last line; the ID comes from `studentid:` or `id:`, and a
missing one warns as the PDF does) and `biochem_headings` (arabic "1. INTRODUCTION" and
"1.1 Theory:" as `\Lab@headings@biochem` does; a heading the author numbered by hand is
left as typed, not numbered twice, which is kinder than the PDF, where a typed number
doubles). `paragraph` gained a `tab` property. The running head ("CHEM341L Fall 2026") is
not drawn: it belongs to the reference template's header, outside the Lua. Tests in
`dependencies/test_office_lua.py` fail before the change and pass after it; the other
courses keep their Roman headings. The two figures kept (0.63 and the 9026-twip text
width) are the `.sty`'s own and the cover's own.

## v1.31.31 — 2026-11-12

**N3.2: figure and table numbers in Word run in document order across every caption
source.** The Word profile numbered a standalone `\LabCaptionBegin{table}` caption from a
counter of its own, so a markdown table followed by one gave two "Table 1" captions, and
the native, figure and chemicals-table captions went on counting without it.
`caption_paragraphs` in `office/nulabreport-office.lua` is now one top-down pass over the
document: a standalone caption takes LaTeX's number from its `\label` (the report's
`.aux`, through pdfmd's `helpers.labels()`) or else the next number of its kind, and the
captions pdfmd had numbered already are renumbered the same way, so a caption in between
moves the later ones on. A caption pandoc-crossref numbered only moves the count. The
first test of `dependencies/test_office_lua.py` (a real `pdfmd report.md -o report.docx`
build, skipped without pdfmd and Pandoc) fails before the change (two tables read "Table
2") and passes after it. No threshold added. The `.sty` changed only in its version
string.

## v1.31.30 — 2026-11-12

**N5.7: `scan_clean.py` says so when the JPEG cannot meet `--target-kb`.**
When every width/quality pair was over budget the last candidate was written
silently (215 KiB against 195 KiB on a noisy photograph). That last candidate
is the smallest tried (smallest width, lowest quality), so it is still
written, now with a warning naming the budget and the actual size; the run
does not fail. A met budget prints nothing. Tests in
`dependencies/test_scan_clean.py` use noise at a 1 KB budget and a plain page.

The package string (`\ProvidesPackage`) catches up here: v1.31.25 to v1.31.29 changed only
the tools in `dependencies/` and left it at v1.31.24, so it says v1.31.30 from this entry
on. No threshold added (`--target-kb` is the existing setting; the width and quality
ladders are unchanged). `nulabreport.sty`'s version string was not bumped.

## v1.31.29 — 2026-11-12

**N5.6: phone-photo orientation is kept by `scan_clean.py`.** The EXIF
orientation tag was never applied to the pixels and the JPEG written did not
carry it, so a photo displayed as portrait came out sideways. The input is now
passed through `ImageOps.exif_transpose()` before conversion, skew and
paper-box detection. New `dependencies/test_scan_clean.py` saves a 1200x800
photo tagged orientation 6 and expects a portrait result (it was landscape
before). No threshold. `nulabreport.sty`'s version string was not bumped.

## v1.31.28 — 2026-11-12

**N5.8: TLC pages of one PDF keep their relative pixel sizes after the final
resize.** Pages rendered at one DPI were each searched independently from
1700 pixels, so 2550x2708 and 1879x3300 pages both became 1700 pixels wide.
`save_pages_under_budget()` now tries the candidate widths on the widest page
and scales every page by the same factor, taking the largest shared scale at
which every page meets `--target-kb`; with no fitting scale it writes the
smallest and warns per page (N5.5). A single image behaves as before.
`process_images()` handles a whole document, `process_image()` keeps working
for one. The module docstring (sec. 1, step 4) says so. Tests in
`dependencies/test_tlc_contour.py` check the 2550/1879 pair keeps its ratio.
No threshold added. `nulabreport.sty`'s version string was not bumped.

## v1.31.27 — 2026-11-12

**N5.5: an unattainable TLC size budget writes the smallest image and
warns.** `save_under_budget()` kept the first (largest) candidate when
none met `--target-kb`, so a 650-pixel candidate of 84 KiB lost to a
1700-pixel one of 571 KiB. It now keeps the last candidate tried, which is
the smallest, and prints a warning naming the budget and the actual size;
it does not fail. A met budget prints nothing. Tests in
`dependencies/test_tlc_contour.py` use a 1 KB budget on noise and a plain
page. No threshold added; `--target-kb` is the existing setting.
`nulabreport.sty`'s version string was not bumped.

## v1.31.26 — 2026-11-12

**N5.4: a small TLC image no longer crashes while saving.** Every default
candidate width was at least 650 pixels, so a valid 500-pixel-wide image had
no candidate and `save_under_budget()` raised `TypeError` after opening the
output. An image narrower than the largest configured width is now also
tried at its own width, and the function exits with a message before opening
the output if no candidate exists. Wider images behave as before. New
`dependencies/test_tlc_contour.py` saves a 500-pixel image (it raised
before). No threshold. `nulabreport.sty`'s version string was not bumped.

## v1.31.25 — 2026-11-12

**N5.3: GC batch inputs with the same file name no longer overwrite each
other.** `gc_tool.py batch` named every output from the input's bare stem,
so `A/run.RAW` and `B/run.RAW` wrote the same CSVs and both chromatograms
read the second dataset. `batch_stems()` now gives only the colliding
inputs the part of their path that tells them apart (`A-run`, `B-run`);
other names stay as before, nothing depends on the processing order, and
a note names both inputs and their new names. It refuses with a message
when the same file is listed twice or the paths do not tell two inputs
apart. Regression tests in `dependencies/test_gc_tool.py` cover the names,
the refusal and a batch run with synthetic data. No threshold. The package
version string in `nulabreport.sty` was not bumped in this commit.

## v1.31.24 — 2026-11-12

**N2.4: overlays consult the palette only for panels without a trace colour.**
An empty `overlay colors` list is harmless when every panel supplies
`trace color`. Otherwise a specific package error names the empty option
and restores the existing default palette before colour selection. Palette
length warnings likewise apply only when a panel uses it. The LaTeX
regression reproduces division by zero and checks explicit panel colours,
the diagnostic and successful default-colour recovery in nonstop mode.
The irspec excerpt markers are unchanged. No new threshold or palette.

## v1.31.23 — 2026-11-12

**N2.3: plot cache keys and replay include the inherited font.** The
shared cache context records encoding, family, series and shape alongside
size and baseline spacing. A LaTeX regression first reproduces identical
keys for Roman, sans, bold and italic plots, then checks distinct keys and
replays each context to verify its complete font selection. The existing
pdfmd cache comparison also includes these four identical plot calls.
The irspec excerpt markers are unchanged. No new threshold.

## v1.31.22 — 2026-11-12

**N2.2: bare captions travel with their dedicated spectrum pages.**
Caption measurement and saved-box construction no longer set the global
bare footer. Each saved page stores its caption and activates it just
before shipout, preserving any pending caption on the text page. The
LaTeX regression reproduces the misplaced caption and checks both `next`
and `previous` pages around a text page with its own bare caption.
The irspec excerpt markers are unchanged. No new threshold.

## v1.31.21 — 2026-11-12

**N2.1: explicit maths environments bypass display splitting.** Displays
containing `\begin` go straight to the original display commands before
measurement or splitting. Their alignment and line breaks remain intact.
The LaTeX regression reproduces the incomplete-environment error and
checks overwide `aligned` and `gathered` displays, ordinary automatic
splitting and the existing `\left` scaling path. No new threshold.

## v1.31.20 — 2026-11-12

**N1.5: comma-separated instructors print on separate lines.** `\LabLines`
expands its field once before mapping the comma list, retaining formatting
commands inside each item. The LaTeX regression reproduces the unsplit
instructor field and checks one instructor per output line. No new threshold.

## v1.31.19 — 2026-11-12

**N1.4: section numerals agree in headings, references and contents.**
House and LaTeX heading styles and `secnumbers` now set `\thesection`;
the house label derives from it. Biochemistry retains its Arabic default.
A two-pass regression fails on the previous Arabic references under Roman
headings and checks labels, references and contents across style switches,
including unnumbered headings. No new threshold.

## v1.31.18 — 2026-11-12

**N1.3: an explicitly selected maths font survives the default hook.**
The end-of-preamble hook consults unicode-math's main-font selection state;
STIX Two Math is applied only when none was selected. An explicit
`\labsetup{mathfont=...}` still overrides that choice. LaTeX regressions
check embedded fonts for selections before and after package loading,
the automatic default and the explicit package override. The previous
code replaces an explicit TeX Gyre Termes Math selection with STIX.
No new threshold.

## v1.31.17 — 2026-11-12

**N1.2: title pages preserve the caller's furniture setting.** Removed the
reset after the title-page group: the group already restores the previous
value. The LaTeX regression fails on the previous code with `furniture=false`
and checks that body furniture stays disabled or enabled as requested.
No new threshold.

## v1.31.16 — 2026-11-12

**N1.1: multiple authors use a comma separator in titles.** The form,
prelab and title page locally print `\and` as ", ". The prelab tests
whether the author is set with `\LabIfSet`, avoiding recursive expansion.
The LaTeX regression reproduces the form and prelab errors before the fix
and checks joined names in all three layouts, plus an empty prelab author.
No new threshold.

## v1.31.15 — 2026-11-11

**N6.6: sandbox setup installs and checks NumPy.** The smoke test uses it
for scan, spectrum and geometry checks. A regression runs setup with stubbed
package managers, reproducing the omission before the fix and checking both
the installation request and import report afterwards. No new threshold.

## v1.31.14 — 2026-11-11

**N6.5: the parts fingerprint includes its linked TeX inputs.** Changes to
`examples/tex/tex/` now invalidate the split-report section's pass. The
regression reproduces the missed invalidation and checks that unrelated
sections remain cached. No new threshold.

## v1.31.13 — 2026-11-11

**N6.4: smoke passes track the selected pdfmd.** The harness resolves its
command before taking a snapshot. The fingerprint covers the selected launcher,
version and Python sources observed in its imports, including an installed
console script. An unidentifiable implementation cannot reuse a cached pass.
A regression test with an installed-only launcher fails before the fix and
passes when its implementation changes. No new threshold.

## v1.31.12 — 2026-11-11

**N6.3: updater text uses UTF-8.** Library, metadata and changelog reads,
merge writes and Git output decoding use UTF-8 independent of the system locale.
The updater regression tests reproduce the failure under a simulated CP1252
default and pass after the fix; Git decoding is checked too.

## v1.31.11 — 2026-11-11

**N6.1: synchronisation preserves indented chemical entries and rejects
duplicate keys.** `scripts/update.py` recognises leading spaces and tabs
before `\DeclareChemical`. Parsing rejects duplicate chemical or bibliography
keys in either input, including identical duplicates. The merged-output
self-check also catches duplicates and reports failure before backups,
temporary files or replacement writes.

Verified: the new merge regression suite fails on the previous code and
passes with the fix: spaces/tabs, comment preservation, idempotence, explicit
`--take`, untouched release corrections, both duplicate input sides,
duplicate proposed output, backups, and CLI refusal without a traceback or
sync record. Existing release libraries parse without duplicate keys. No
new threshold. Manual updated and rebuilt.

## v1.31.10 — 2026-11-11

**N5.2: GC half-height widths are interpolated, never extrapolated.**
`gc_tool.py` requires each pair of crossing samples to bracket half-height.
A valley above that level leaves the width and triangulation area
unresolved (`nan`), excluded from triangulation percentages. The existing
trapezoidal measurement remains available. No new threshold.

Verified: two overlapping Gaussians reproduce a width of about 9 min on
the previous code. With either peak tallest, the unresolved side now gives
`nan` and no triangulation percentage, while trapezoidal areas remain
finite and their percentages total 100. An isolated Gaussian matches its
analytic FWHM within one sample; exact half-height endpoints also pass.
All GC regression tests pass. Manual and tool notes updated.

## v1.31.9 — 2026-11-11

**N5.1: GC exclusions no longer acquire interpolated area.** `gc_tool.py`
keeps contiguous finite segments separate for noise estimation, smoothing,
baselines, apex detection and measurement. A boundary search that reaches
missing samples is unresolved: auto mode omits that peak; manual mode gives
a diagnostic. Returned apex indices refer to the original input. No new
threshold: the minimum segment length follows the three samples needed for
an apex, and the existing noise and boundary rules are retained.

Verified: the new GC regression suite first reproduced the fabricated area
and then passed. It covers peaks truncated on either side, complete peaks
on both sides of an exclusion (matching independent segment runs under all
four baseline modes), finite integration windows and percentages, and empty
or isolated finite runs. The suite runs in the smoke harness. Manual and
tool notes updated.

## v1.31.8 — 2026-11-11

**N4.3: absent tick marks give a calibration diagnostic.**
`spectrum_digitize.py` rejects fewer than two ticks before indexing the
first mark. Its existing `CalibrationError` handler prints the axis and
required count and exits 1, without a traceback or output CSV.

Verified: zero/one-tick unit cases and an axes-only MS CLI image. The empty
case and CLI test reproduce the old `IndexError`, then pass with the fix;
all spectrum regression tests pass. No new threshold: a line calibration
already requires two marks. Manual and tool notes updated.

## v1.31.7 — 2026-11-11

**N4.2: NMR axes cover unlabelled tall peaks.** `spectrum_digitize.py`
calculates each main/inset axis's upper limit from its full trace as well as
its labels. The trace uses the existing unlabelled-axis headroom (10 times
the layout unit); no new margin or threshold is introduced.

Verified: synthetic CLI images containing a 100% TMS peak or an unmarked
solvent peak and a shorter labelled peak fail on the previous code (limits
below 100) and pass with the fix. Both inset layouts are covered, comparing
CSV maxima with the generated lists and TeX limits. Calibration regressions
also pass. Manual and tool notes updated.

## v1.31.6 — 2026-11-11

**N4.1: missing major ticks no longer change the calibrated scale.**
`spectrum_digitize.py` retains the period found by `split_major()` instead of
using the median gap between surviving majors. A lost mark can span several
periods without changing `FIRST:STEP`. No new detection threshold.

Verified: the new synthetic calibration tests fail on the previous code
(190 instead of 180 ppm at the second major) and pass in both axis directions
with major indices 0, 10, 30, 50; the single-length ruler case also passes.
The tests run in the smoke harness. Manual and tool notes updated.

## v1.31.5 — 2026-11-11

The manual disables hyphen ligatures in its typewriter font, so command-line
options such as `--flatten` print and copy with both hyphens. Roman text keeps
its usual en and em dashes. The rebuilt manual's extracted text has 32 en
dashes, down from 141; the 109 removed were in the monospace font. A separate
LuaLaTeX probe checked both `--` and `---` in monospace alongside roman dashes.

## v1.31.4 — 2026-11-10

**`tools/scan_clean.py --flatten`: its five other numbers are options.** v1.31.2 left the
scale of the paper-white estimate and the levels as named constants set by eye in the
prototype; the author (2026-11-10): a number that changes behaviour is a setting. Each is
now an option whose default is the old constant, which stays at the top of the script
under its old name: `--flatten-scale` (4: the paper white is estimated on a copy this many
times smaller; a whole number, 1 or more), `--flatten-floor` (60: the estimate never goes
below it, so a dark desk corner is not divided into white; above 0, at most 255),
`--flatten-black` and `--flatten-white` (0.12 and 0.92: the share of the local paper white
at or below which a pixel prints black and at or above which it prints white; 0 <= black <
white <= 1) and `--flatten-gamma` (1.15; above 0). The help text, the docstring and the
manual say they were set by eye on three LR9 photos, not measured. A value out of range is
refused (exit 2) before anything is written. `flatten_paper()` and `process()` take them
as keyword arguments with the old defaults, so a caller that imports them is unchanged.

Checked: on the three LR9 photos the PNG and JPEG are byte-identical to v1.31.3's (which
match the outputs v1.31.2 was checked with) without `--flatten`, with `--flatten`, and
with `--flatten` and all seven `--flatten-*` options spelled out at their defaults (`cmp`,
18 pairs). Each of the seven options at another value changes the PNG; nine out-of-range
values (scale 0 and 2.5, floor 0 and 256, black -0.1, black 0.5 with white 0.4 and with
white 0.5, white 1.1, gamma 0) exit 2 with no output. The smoke-test section
"scan_clean.py" adds one check (the defaults spelled out give the same JPEG,
`--flatten-gamma 3` a different one, black above white is refused); it fails on a copy
that ignores `--flatten-gamma` and on one that drops the black/white check. Only that
section and "irspec excerpt" were run, not the whole smoke test. Manual: the Tools
section's `scan_clean.py` entry.

## v1.31.3 — 2026-11-10

**A report PDF's attached source leaves the comments out (`strip-comments: true`).** Since
v1.27.8 (and v1.28.7 for pre-labs and General Chemistry) `metadata.yaml`,
`prelab-metadata.yaml` and, generated from the first, `genchem-metadata.yaml` set
`strip-comments: false`, so the source attached to every report PDF was a full copy,
comments included: an author's private NOTES comments in `report.md` shipped inside every
PDF handed in. The author (2026-11-10): "let's actually strip comments true, default
change, but that is fine". All three files now set `strip-comments: true` (pdfmd's own
default): the attached source loses the `<!-- -->` comments of the Markdown, the
preamble's `%` comments, the text between `.bib` entries and the `#` comments of the YAML
files. The text, the tables and the settings still travel and `pdfmd --restore` still
writes the folder back; what no longer comes back is the comments, so the restored YAML
files are no longer byte-identical to the originals (the v1.27.8 entry's promise). One
report that wants the full copy says so in its own front matter:
`pdfmd-options: {strip-comments: false}`. The comments beside the setting in
`metadata.yaml` and `prelab-metadata.yaml` say this; the manual never described the
setting, so it is unchanged.

Checked through pdfmd 3.33.66 (`scripts/pdfmd`, scratch XDG config/cache/data folders, the
kit found through the TeX tree), a small report with
`<!-- NOTES: PRIVATE-NOTE-7f3a ... -->` and `.pdfmd/config.yaml`
`options: {kit: nulabreport:genchem}`, its attachments saved with `pdfdetach -saveall`:
before the change the note is in `pdfmd-source.md`; after it, it is not (also with
`kit: nulabreport:orgchem`, which reads `metadata.yaml`); with the front-matter opt-out it
is there again. The full smoke test passed with v1.31.1 to v1.31.3 in place (1257 s, all
checks), irspec's `irspec-ir.sty` regenerated for v1.31.3.

## v1.31.2 — 2026-11-10

**`tools/scan_clean.py --flatten`: divide by the local paper white, for a page with a
shadow across it (opt-in).** The default clean-up is one global autocontrast (then a
brightness, contrast and sharpness bump), which sets a single black and white point for
the whole page: on the LR9 photos the text under a shadow went nearly black with it.
`--flatten` replaces that step: per colour channel, on a copy four times smaller, a max
filter (grey dilation, which removes the thin ink) and a wide Gaussian blur estimate the
paper's own white at every point, the page is divided by it, and levels make the paper
white and keep the ink dark. The two sizes are options, as fractions of the cropped page's
short side: `--flatten-dilate` (default 0.044) and `--flatten-blur` (default 0.025), which
reproduce the prototype the method was found with (`flatscan.py`, written for LR9: a
21-pixel max filter and a blur of radius 12 on a quarter-size copy of a page about 1900
pixels across). The level constants (black 0.12, white 0.92, gamma 1.15, a floor of 60
under the paper estimate) are the prototype's, set by eye; they stay named constants at
the top of the script. Without the flag nothing changes.

Checked: without `--flatten`, PNG and JPEG are byte-identical to v1.31.1 on the three LR9
photos and three synthetic pages. With it, the three photos were looked at beside the
default and the prototype's output: the shadow is gone and the printed and handwritten
text is readable on all three, where the default had blackened half of one page; the
result matches the prototype's by eye (a faint colour cast where the shadow was, as in the
prototype). The smoke-test section "scan_clean.py" adds a synthetic page whose paper falls
from 235 to 105 under a shadow: `flatten_paper()` gives paper 255 and ink 58 on the
shadowed side (the default: paper 88, ink 0), and the check fails when the function is
replaced by the autocontrast; `--flatten` from the command line keeps the box. Manual: the
Tools section's `scan_clean.py` entry.

## v1.31.1 — 2026-11-10

**`tools/scan_clean.py` no longer writes a sliver without a word.** On a phone photo with
a strong shadow across the page (CHEM101L LR9) the paper-box finder returned
`bbox=1097,2465,1897,2474`, a box 9 pixels high, and the tool wrote a 3 KB JPEG of it with
no warning. A detected box that covers less than `--min-paper-frac` of the straightened
frame (default 0.30, the share the bug report suggested; a real page photo covers 0.8 to
0.95; 0 turns the check off) is now named in a WARNING on stderr and the whole frame is
used instead. `find_paper_bbox()` is unchanged; the check is a new `check_paper_bbox()`
called by `process()`.

Checked: on the three LR9 photos the shadowed one warns (the box is 0.1 % of its 1934x2570
frame) and now gives a 186 KB JPEG of the whole page; the other two give byte-identical
PNG and JPEG output to v1.31.0, and so do two synthetic pages. A new smoke-test section,
"scan_clean.py" (in `--quick`), builds a synthetic frame whose only bright run is an
18-row band (the box warns, the whole frame is used; with `--min-paper-frac 0` the old box
is kept) and a page on a desk (its box unchanged, no warning); with the default set to 0
its first check fails. Manual: the Tools section's `scan_clean.py` entry.

## v1.31.0 — 2026-11-05

**A built-in `uvvis` plot kind, and the UV-Vis tools behind it.** A UV-Vis spectrum
(absorbance against wavelength, nm) is `\labplot[kind=uvvis]`: the example kind the manual
and `plot-kind-demo.tex` told a report to define itself is now in the package, with the
same columns (`wavelength`, `absorbance`), `apex` labels (a band's λmax above it, an empty
name prints the wavelength), a framed box, pgfplots' own major ticks and four minor ticks
between them. No `xmin`/`xmax` by default (the scan's own ends). **The range is chosen as
for IR, with `xmin=`/`xmax=` in the call, and the y axis fits what is left in view**
(pgfplots ignores the points outside the window): checked on a real 200–700 nm scan whose
deep-UV end sits at A 4.5–4.9 (the author's guess: an old deuterium lamp); `xmin=350`
gives −0.1 to 0.5, not 0 to 5. **The window also drops the data outside it**
(`restrict x to domain`, ±2 % of the window as margin; one-sided: the open side unbounded,
10 nm margin): pgfplots took the y limits from the window but still turned every point
outside it into a coordinate, and a saturated end more than ~60 times the axis height
stops with "Dimension too large" (found by the smoke test's new probe, A = 40 below 300 nm
with `xmin=350`; the first version of the fix then crashed on `xmin=` alone, because the
open bound went through pgfmath: now a literal). The probe checks `xmin` alone,
`xmin`+`xmax` and none.

**New tools (not in irspec's scope, for now).**
- `tools/vspd_tool.py` (`.vspd`, one spectrum, LabSolutions UV-Vis): `info`, `convert`
  (`wavelength,absorbance`, ascending; the file stores float32 doubles, descending),
  `peaks` (the peak picks made in LabSolutions as a peak list plus the `ymax` that clears
  the labels, for a window) and `verify` against the instrument's text export. Verified on
  one file: wavelengths identical, all 101 values equal after the export's 3-decimal
  rounding (largest raw difference 0.00049); a corrupted export value makes it exit 1.
  Only Absorbance has been seen.
- `tools/parse_vqud.py` rewritten to read `Column Configuration` (RowID-keyed, complete)
  instead of zipping the partial `Column Data` streams by position, which crashed on a new
  file (24 row IDs, 6 results, 0 standard readings). Also reads `.vqum` (method:
  wavelength, repeats, slit, formula, unit) and `.vqut` (template) with `info`, writes a
  `_calibration.csv` (refit K1, K0, r² next to the pair the file stores), detects the
  wavelength column by name (`WL510.0`, no longer only `WL540.0`) and needs `olefile`.
  Command line unchanged. **Checked** against all 24 printed rows of the report's PDFs
  (conc and absorbance: 0 differences) and its printed K1 5.16493, K0 0.0373612, r²
  0.99838. **Against the older CHEM341L file:** `standard_summary` byte-identical;
  `standard_full` differs in one cell (group 15 Rep 1: the old Column Data said 0.106, the
  record and its double 0.10549 say 0.105: a stale cache); the sample tables now have all
  24 rows, where the old output showed 6 labelled "only reading stored". In that older
  file the stored K1/K0 is not a refit of its standards: reported as `DIFFERS`.

`examples/tex/plot-kind-demo.tex` shows the built-in `uvvis`, a narrowed range, and a new
kind (`visible`) defined in the file's own preamble; it uses `\raggedbottom`, since the
package's `\flushbottom` stretched its first page. Manual: the plot-kinds section (new
`visible` example and the `uvvis` paragraph) and the Tools section (`parse_vqud.py`
rewritten, `vspd_tool.py` added); its version line and table were still 1.28.10 and now
read 1.31.0 (the body was not re-audited between those versions).

Checked: `smoke-test.sh` all checks passed (1031 s, full parallel run, nothing cached),
including the new uvvis probe (full axis, `xmin`+`xmax`, `xmin` alone); irspec's own tests
pass (199 OK, 2 skipped) with the regenerated excerpt. Not covered: `vspd_tool.py` (no
`.vspd` fixture: no OLE writer here), `kind=uvvis` in `\labstack`/overlay, `%T` files.

## v1.30.6 — 2026-11-04

**lua-ul is loaded with `[soul]`.** Under LuaLaTeX the package loaded `lua-ul` bare,
before Pandoc's own `\usepackage[soul]{lua-ul}` (strikethrough, underline) and before
pdfmd's highlight header, which loads it the same way, so any document using those stopped
with "Option clash for package lua-ul". Now the first load carries `[soul]` too (`\ul`,
`\st`, `\hl` are only aliases of lua-ul's own commands; nothing else changes).

Checked: `pdfmd examples/tex/markdown-authoring-demo` builds with lualatex (it failed with
the clash before).

## v1.30.5 — 2026-11-02

**biochem: a lighter page footer.** The grey rule and the vertical bar are
0.75 pt instead of Word's 2.25 pt, and the page number is set in the body font
and size, in black (regular weight, not bold blue sans 16 pt). It keeps its
position.

Checked: `smoke-test.sh --quick` all checks passed (333 s); the Lab 4 report builds
with no warnings.

## v1.30.4 — 2026-11-02

**biochem: the page footer no longer crowds the text.** From page 2 the grey rule
sat 5 pt under the last line of text, because the body ran to the 1 in bottom
margin and the rule is drawn 0.93 in up. The kit's bottom margin is now 1.15 in
(footskip 34 pt), so the rule has a clear line of space above it and the page
number stays exactly where it was.

## v1.30.3 — 2026-11-02
`biochem`: the package numbers the headings.

- Headings are numbered by the package, arabic: `1. INTRODUCTION`, `3.1 Results:`
  (sections to depth 2). v1.30.0 to v1.30.2 switched numbering off and expected
  `# 1. Introduction` typed into the markdown, which hard-coded the numbers in the
  report; that is gone. Write `# Introduction` and `## NanoDrop results`. A typed
  number now doubles up ("1. 1. Introduction"). Prose such as "see Section 3.1" is still
  plain text.
- Checked: `smoke-test.sh --quick` all checks passed (332 s); the Lab 4 report builds
  with no warnings.
- Manual and `CLAUDE.md` brought in line (they still described v1.30.1's term rule and
  Bodoni head).

## v1.30.2 — 2026-11-02
`biochem`: the term boundaries from the registrar's calendars, and the head and page
number as the author sees them in the Word reports. 1.30.0 to 1.30.2 are one uncommitted
piece of work; this entry supersedes the head font, page-number and term lines of v1.30.1
below.

- **Term boundaries, from data.** v1.30.1 had guessed them (January to May Spring, June
  and July Summer, August to December Fall), which is wrong: Summer starts on May 31 2027
  and Fall on August 17 2026. Read from `registrar.nu.edu.kz` ("UG and GR Academic
  Calendar" PDFs of 2024-25, 2025-26 and 2026-27), the middle of each break (end of the
  final exams to the first day of classes): Fall to Spring December 24, 27, 26 (gaps of
  40, 32, 32 days), Spring to Summer May 21, 20, 18 (23 to 25 days), Summer to Fall August
  6, 5 (24 days; only two Summer to Fall gaps were available, AY 2026-27's is not
  published yet). Rule: Fall August 5 to December 25, Spring December 26 to May 19
  (December 26 to 31 are the Spring of the next year), Summer May 20 to August 4. The
  calendar moves by days a year and each break is three to five weeks wide, so the
  midpoint holds; the source URLs and the arithmetic are in the comment above
  `\LabBiochemTerm`. The first date of a list decides. Built for the seven days either
  side of the three boundaries: all correct.
- **Head font.** Algerian, bold and slanted (what Labs 2 and 3 have and the author has
  seen most often), else the body font in bold italic small capitals. The fallback uses
  `\addfontfeature{Letters=SmallCaps}`, not `\scshape`: NFSS has one shape axis, so
  `\scshape` replaced `\itshape` and gave an upright head in a body font without a
  small-capitals face (found with `mainfont: Times New Roman`). Bodoni 72 Smallcaps (Lab 1)
  is no longer in the chain; `headfont: Bodoni 72 Smallcaps` still gives it. A font
  without a bold or italic face gets a synthetic one (`AutoFakeBold`, `AutoFakeSlant`), as
  Word does.
- **Page number.** Word's footer, from page 2: a grey #808080 rule 2.25 pt thick across
  the text width, a vertical bar of the same grey 0.68 in from the left margin, and the
  number right-aligned against it in bold sans 16 pt, Word blue #4472C4. Measured on the
  Lab 3 and Lab 1 PDFs (rule 0.96 to 0.93 in above the edge, bar x 1.43 to 1.46 in, 0.25
  in tall) and reproduced to the hundredth of an inch on a test page. Lab 1 has the same
  rule and bar with a plain black 11 pt number; Lab 3's was followed, the one the author
  pointed to. The kit sets `footskip=23pt`.
- **Checked.** `dependencies/smoke-test.sh --quick` passed (99 ok, 0 FAIL, 331 s); the
  full run was not run. The Lab 4 report builds (3 A4 pages with
  `mainfont: Times New Roman`) and was looked at; the term rule was built for seven dates
  around the three boundaries.

## v1.30.1 — 2026-11-02
`biochem` is closer to the Word forms: tables, colours, head, page number, term. Found by
the author laying the first build beside the Word PDF of Lab 2. 1.30.0 was never committed
or pushed, so both entries ship together.

- **Tables: grid, roomier.** The kit's `biochem` mode carries
  `metadata: {tablestyle: grid}` (a per-mode default of the kit; no new metadata file), so
  a markdown table is a ruled grid with the caption below, as on the Word forms and in
  genchem. The cell padding is new and settable: `\LabGridFont`, `\LabGridColsep`,
  `\LabGridStretch`, keys `gridfont`, `gridcolsep`, `gridstretch` of `\labsetup`. genchem
  keeps `\footnotesize`, 3 pt, 1.15; biochem is `\small`, 6 pt, 1.5 (the Word rows are
  0.42 in apart on 13 pt text, hand-sized; this is roomier than genchem, not a copy).
  `nulabreport.lua` writes `\tabcolsep=\LabGridColsep` before it measures the columns; it
  used to write a literal `3pt`, which is the same for every course but biochem.
- **Colours.** `biochem` takes the `word` scheme that genchem already used
  (`\Lab@genchemschemetrue`): citations and cross-references are plain black, an address
  is Word-blue and underlined. Before, they were `nuirred`. The reference list is the same
  list as genchem's (APA 7 entries, numbered, hanging 0.5 in), now with those colours;
  nothing else about it differs between the two modes.
- **Running head.** 14 pt, flush right, in the first installed of Algerian (Labs 2 and 3)
  and Bodoni 72 Smallcaps (Lab 1, ships with macOS), else italic small capitals of the
  body font; `headfont: Name` or `\labsetup{headfont=Name}` overrides it. The term is no
  longer a fixed string: `term:` if given, else Spring, Summer or Fall and the year from
  the first date in `performed:`, else from `date:` (January to May Spring, June and July
  Summer, August to December Fall; `\Lab@termfrom`, which reuses the date parser, so every
  date form it knows works). A date it cannot read gives a package warning and a head
  without a term. Note: Lab 1 and Lab 3's own heads say "2026" on page 1 and "2024" from
  page 2, an unedited header in the Word file; the package prints one term on every page.
- **Page number.** Bottom left, 0.5 in inside the margin, sans 11 pt, none on page 1, as
  in all three Word reports (Arial 11 pt in Lab 1, bold 16 pt in an accent bar in Lab 3,
  so the bar is not copied). It was centred and on every page.
- **Not changed.** The font (the author's call: `mainfont:`), the house headings, and the
  title being the report's own rather than "Lab report".
- **irspec** `irspec-ir.sty` header regenerated again (not committed).
- **Checked.** `dependencies/smoke-test.sh --quick` passed (99 ok, 0 FAIL, 317 s); the
  full run (parts, templates and snippets, plot cache) was not run. The Lab 4 report
  builds to 4 A4 pages and was looked at; the term rule was built for six
  `performed:`/`date:`/`term:` cases.

## v1.30.0 — 2026-11-02
The `biochem` option is a real layout: the CHEM341L report form. Before, `biochem` only
changed the footer strapline, which a biochemistry report does not print at all (the
course has no letterhead; see below).

- **What the Word reports look like** (CHEM341L Lab 1, 2 and 3 of Fall 2026, read from
  their PDFs, 2026-11-02): "CHEM341L Fall 2026" in small capitals at the top right; a
  centred bold underlined title; one line with `Name: ...` at the left margin and
  `ID: ...` from 63 % of the text width (pdfplumber: 0.636 on Lab 1, 0.632 on Labs 2 and
  3); a rule 0.084 to 0.092 in under that line; 0.75 in side margins; 13 pt Times New
  Roman, an 18 pt title and a 14 pt head; then the answers. No logo, no footer badge, no
  separate title page. Lab 3's page 2 has a plain page number.
- **New** (`nulabreport.sty`): `\ifLab@biochem`, set by the `biochem` option. It (1)
  selects the page style `labbiochem` (running head 14 pt, flush right, `course` or
  CHEM341L, then `term`; centred page number; a plain LaTeX page style, not the eso-pic
  overlay), (2) switches the furniture overlay off, as `prelab` does, (3) uses
  `\LabBiochemTitleBlock` as `\maketitle` and (4) sets `secnumbers=none`, because the
  report numbers its own headings in the markdown ("1. Introduction", "3.1 ..."); the
  house heading style is otherwise unchanged (bold, upper case, 12 pt).
- **Front matter.** `studentid:` (alias `id:`) fills `\LabStudentID`, `term:` fills
  `\LabTerm`; both are in `nulabreport-pdfmd.yaml`. A missing student ID gives a package
  warning, since the form has the field. `performed:` prints a "Date performed" line under
  the rule and is otherwise left out. pandoc glues `subtitle:` onto the title with a
  `\par`; the title block cuts it there so that only the title is underlined and the
  subtitle follows centred, not underlined.
- **Kit.** `nulabreport.kit` gains the mode `biochem` (aliases 341, chem341, chem341l;
  defaults `metadata.yaml`, with `\geometry{left=0.75in,right=0.75in,bottom=1in}` from the
  kit (the Word forms' margins; no footer badge to leave room for), `metadata.yaml`
  otherwise, since the Word forms disagree on page size: Lab 1 is Letter, Labs 2 and 3 are
  A4, and the package's A4 is kept). Choose it with
  `pdfmd-options: {kit: nulabreport:biochem}` in the front matter or
  `pdfmd --kit nulabreport:biochem`.
- **`nulab.bib`** (user data, no version bump of its own): seven sources for the CHEM341L
  Lab 4 report (`chem341l-manual-lab4`, `thermo-purelink-quick-plasmid-qrc`,
  `thermo-t042-nanodrop-ratios`, `wilfinger1997`, `birnboim1979`, `cshp-te-buffer-2025`,
  `neb-a260-a230-faq`). The report's hand-typed `[1]` ... `[7]` became `[@key]` citations
  and its reference list a `::: {#refs}` block. citeproc numbers by first appearance, so
  the numbers differ from the hand-typed ones (the Birnboim and Doly paper, typed as 5, is
  2).
- **First build looked wrong to the author** (2026-11-02, next to Lab 2's PDF) and the
  cause was measured, not guessed: the rule was 0.33 in under the Name line instead of
  0.09 and `Date performed` sat below it, the head was 12 pt, the ID at 0.62 and the
  margins 1 in. All four are fixed above. Still different on purpose: the font (STIX Two,
  Word has Times New Roman, 13 pt), the house upper-case bold headings (the Word forms use
  sentence-case bold lines such as "I- Physical properties:"), and a specific title (the
  forms print "Lab report" alone).
- **The student ID in examples.** The first version of this entry put a real student ID in
  the `.sty` comment and the manual's example; both now read `20XXXXXXX`. Never use a real
  ID as an example value.
- **Checked** on the Mac, `pdfmd --no-cache` (lualatex): the Lab 4 report builds to 4 A4
  pages; the head, the underlined title, the Name/ID line and the references render as
  intended (looked at at 80 dpi; not compared pixel by pixel with the Word PDFs, which are
  Word's own layout and font, Times New Roman). `dependencies/smoke-test.sh --quick`
  passed (99 ok, 0 FAIL, 361 s). The full run, with the three slow sections (parts mode,
  templates and snippets, plot cache), was not run.
- **Not done.** `templates/CHEM341L/` (CHEM341L issues a different form per report; one
  real report now exists, Lab 4, but its sections are the manual's list for that one lab).
  A calibration-curve plot kind (`docs/TODO.md`). The manual's `.tex` has the new
  `biochem` row and paragraph; its PDF was not rebuilt.
- **irspec.** The fallback style excerpt `irspec-ir.sty` was regenerated for the new
  version (header only, 3 lines); that change is in `~/dev/py/irspec` and is not
  committed.

## v1.29.2 — 2026-10-31
Tables inside `multicols` follow `tablestyle`. v1.29.1 wrote them with booktabs rules and
the caption above whatever the style was, so in a `genchem` or `qca` report
(`tablestyle: grid`) the tables beside them were fully ruled and these were not.

- **Fix** (`nulabreport.lua`): `table_flat` reads `table_style`. Under `grid` it uses `|`
  column fences, `\hline` above and after every row, the caption below by `\captionof` and
  `\tabcolsep` 2 pt (3 pt fills more than a column of three narrow columns); otherwise
  nothing changes. The tabular now starts with `\noindent`, so a grid table is not pushed
  right by the paragraph indent into the next column.
- **Checked** on the Mac with CHEM220L LR6's three tables (37, 26 and 31 rows) in
  `multicols{3}` under the `qca` kit: each is ruled, aligned to its column, with the
  caption below, numbered Table 1 to 3. The booktabs path was checked by the smoke test
  only (the LaTeX it writes), not by eye.

## v1.29.1 — 2026-10-31
Tables inside `multicols` build. A markdown or pdfmd `.csv` table between a raw
`\begin{multicols}{N}` and its `\end{multicols}` used to stop the build with
`Package longtable Error: longtable not in 1-column mode`, because every table is a
`longtable`. Found with CHEM220L LR6, where the three titration tables (26 to 37 rows) are
set side by side.

- **Fix** (`nulabreport.lua`): `MarkMulticols` (a `Pandoc` pass before `Table`) marks
  every table between the two raw blocks, descending into Divs (a pdfmd `.csv` block is
  one), and `Table()` writes a marked table with `table_flat`: a plain `tabular` (booktabs
  rules, `\footnotesize`, `\tabcolsep` 3 pt), the caption above it by `\captionof{table}`,
  widths taken from `\linewidth` (the column). The caption carries the `\label`, so
  `\cref{tbl:id}` and the numbering (Table 1, 2, 3 in the columns, the next ordinary table 4)
  work as before. Tables outside multicols are unchanged.
- **How to write it.** The begin and the end each in their own `{=latex}` fence (a bare
  `\begin{multicols}` makes pandoc stop reading markdown inside it), and `\columnbreak` in
  a fence between the tables.
- **Checked** on the Mac with three 37, 26 and 31-row CSV tables in `multicols{3}`: they
  build, one per column, the first two whole on one page, `\cref` resolves to the right
  numbers, and a pipe table after the block is still a `longtable`. A new smoke-test
  section reads the LaTeX the filter writes.
- **Not checked.** A table wider than its column (it protrudes: a 4th "Note" column did in
  the test; leave it out or shorten it). Page breaks inside such a table do not happen,
  which does not matter while a table fits a column. Word and HTML output (`Table()`
  returns nothing for them, the raw blocks are dropped); pdfmd's office filter was not
  tried.

## v1.29.0 — 2026-10-31
`nulabreport.kit`: the package is a pdfmd kit (pdfmd 3.31.34 or newer;
`pdfmd --kits nulabreport` lists and checks it). Four modes: `genchem` (aliases 101, 102),
`qca` (220), `orgchem` (211, 212, with the title page and `\labsetup{chembleed=0.35in}`,
as `templates/CHEM212L/preamble.tex`) and `prelab` (the pre-lab checklist: the `prelab`
option and `prelab-metadata.yaml`, so such a document needs only a `title:`). A mode names
a package option and a metadata file of this folder (`genchem-metadata.yaml` for genchem
and qca, `metadata.yaml` for orgchem), so the kit holds no copy that could drift from the
generated file; the version comes from the `.sty` and the macro keys stay in
`nulabreport-pdfmd.yaml`. With `options: {kit: nulabreport:qca}` in a course folder's
`.pdfmd/config.yaml` a report needs no `metadata/` folder and no `preamble.tex`; a folder
that has them builds as before. The kit adds `\input{chemicals}` and the filter, and an
attached source carries the `.sty`, the `-pdfmd.yaml`, `chemicals.tex` and `assets/`, so a
restored report rebuilds with no kit. `nulabreport.kit` is in the smoke test's hash
(`ROOT_FILES`, `CORE`); `scripts/pack.py` packs it with the core files. README and
CLAUDE.md §4 name it.

## v1.28.30 — 2026-10-31
`steelblue` (#4682B4) and `firebrick` (#B22222) are defined, with R's own names and
values, so a chemfig or TikZ figure can use the colours of the report's R plots
(`\color{steelblue}`) without a `\definecolor` in the figure block. Only these two; others
are added when a figure needs them. `xcolor` is still loaded without `svgnames`.

## v1.28.29 — 2026-10-31
A plot placed `[H]` right after a float that is waiting for a page no longer overflows the
page. Found while comparing `LR_sample_plots` on Windows and on the Mac, where it looked
the same: page 5 had the titration plot's x-axis label and its caption printed over the
footer ("Department of VolumeChemistry,ofSchooltitrantof ..."), and page 6 held only the
"REFERENCES" heading.

- **Cause.** The two-run chromatogram stack (a `[t]` float) did not fit at the foot of
  page 4 and was carried to the top of page 5, which cut that page's room from 688 pt to
  260 pt. The section heading and the `[H]` plot after it (323 pt) are one block LaTeX
  will not split, and sat at the top of that page, so there was no break to take:
  `Overfull \vbox (53.26pt too high)`. The empty "REFERENCES" page was the same overflow
  pushing the last heading over.
- **Fix** (`\Lab@placeplot`, used by `\labplot` and everything built on it): an `[H]`
  figure becomes `[t]`, with a package warning, only when a float is waiting, the figure
  does not fit what is left of the current page, and it would not fit at the top of the
  next page behind the floats that page takes from the queue (stopped at the first one
  over the `\topfraction`/`1 - \textfraction` cap). Otherwise `[H]` is as before, so
  nothing changes in a report without a waiting float, in landscape, or where the plot
  fits. `[none]` is still the way to keep a plot at one spot.
- **Cost, stated.** The demoted plot waits behind the stacks, so its heading can end up
  pages before it (in `LR_sample_plots`, "V. A BUILT-IN PLOT KIND" stands on page 3 and
  Figure 8 on page 6). An overflowing page is the worse of the two. Keeping the heading
  with the plot would need a hook in the section headings; not done.
- **Not measured, estimated.** The plot's height is read from the call's `height=`
  (default 9.5 cm) plus the axis label and two caption lines. Drawing the plot into a box
  to measure it changes where the waiting floats land (Figure 5 came out before Figure 4
  in the fixture), so it is not done. A stack's height is not read this way, so a stack is
  under-estimated, which leaves the old `[H]` behaviour.
- **Checked** on the Mac with the fixture: no overfull box, figure order unchanged (1 to
  8), 6 pages, one warning (Figure 8). Not checked: a real report with waiting floats;
  Windows.

## v1.28.28 — 2026-10-30
The smoke test finds fonts on Windows. It asked `fc-list`, which Windows does not have, so
it concluded that STIX Two and JetBrains Mono were missing and tested with TeX Gyre Termes
instead. No change to any report, and none on macOS or Linux, where `fc-list` exists and
is asked as before (`fc-list : family`).

- **`have_font FAMILY`** (`dependencies/smoke-test.sh`) replaces the five `fc-list | grep`
  checks and the two captured font lists. Only when `fc-list` is missing does it ask
  LuaTeX's own font database (`luaotfload-tool --find`), which is what the builds use. A
  family found there is a family the builds can load.
- **On Windows the test now runs with the house fonts**, not the fallback. The
  markdown/plain-LaTeX parity check, which needs STIX Two Text and JetBrains Mono and was
  skipped before, now runs and passes. No other check changed its result: 110 ok and the
  same 2 FAIL as before (`irspec-ir.sty` out of date; parts mode, which needs symlinks).
- Checked on Windows 11 (full run on a tree with this change and v1.28.26; this branch
  itself was not run whole, as it has no symlinks to run parts mode with). **Not
  checked:** macOS, Linux (the `fc-list` branch is the old one, but I have not run it).

## v1.28.27 — 2026-10-30
Windows checkouts without symbolic links now say so, instead of failing deep inside a
build. No change to any report, and none on macOS or Linux (a checkout there has real
links).

- **Cause.** The repository tracks 32 symbolic links (`examples/tex/*`, the templates' and
  `parts-*/metadata/*` files). Git on Windows writes them as plain text files holding the
  target path unless Developer Mode is on and the clone was made with
  `core.symlinks=true`. Parts mode then failed with "Error at metadata.yaml line 1, col
  1".
- **README (Install)** tells the reader to turn on Developer Mode and clone with
  `git clone -c core.symlinks=true <url>`.
- **`scripts/install.cmd`** prints the same when `git config core.symlinks` is `false` for
  this folder.
- **`dependencies/smoke-test.sh`** stops at the top (exit 2, nothing run) when a tracked
  symlink is a plain file, naming how many and one example. It does not try to resolve
  them.
- **`templates/new-report.sh`** stops under Git Bash/Cygwin (like `install.sh`): `ln -s`
  there makes copies, which go stale. No `new-report.cmd`.
- Checked on Windows 11: the smoke test stops with the message on a checkout without
  symlinks; `bash -n` on both shell scripts. **Not checked:** a checkout with Developer
  Mode on (the test then passes the new guard by construction, not by a run), macOS,
  Linux.

## v1.28.26 — 2026-10-30
The smoke test runs on Windows (Git Bash). It assumed macOS in six places; nothing it
checks was loosened. No change to any report, and none to what the test does on macOS or
Linux.

- **`pdftotext` is Poppler's, asked for UTF-8 and LF** (`dependencies/smoke-test.sh`,
  `plot_cache_check.py`). Poppler's defaults follow the platform: on Windows the code page
  and CRLF, so a wrapped date left a `\r` in the text (`[c] 20th and 27th August...`
  failed) and an en dash came out as a hyphen. Git for Windows also ships Xpdf's
  `pdftotext` (4.06), which has no `-bbox` and sits before Poppler on `PATH`; with it the
  plot-cache check read one word per page and "passed" vacuously. The test now stops with
  "put Poppler's bin folder first on PATH" when `pdftotext -v` does not say Poppler.
  `-enc UTF-8 -eol unix` are Poppler's defaults on macOS and Linux.
- **`IRSPEC_SRC` can be set** (`${IRSPEC_SRC:-$HOME/dev/py/irspec/src}`); the default is unchanged.
- **The `spectrum_digitize` import check passes its folder through `argv`** instead of
  pasting `$HERE` into the Python source: under Git Bash `$HERE` is `/d/work/...`, which
  native Windows Python cannot read.
- **pdfmd's cache is isolated on Windows too.** pdfmd keeps its cache in
  `%LOCALAPPDATA%\pdfmd` there and ignores `XDG_CACHE_HOME`, so the run wrote into the
  user's real cache. `use_cache_home` sets both (the second only under MSYS/MINGW/CYGWIN),
  and `plot_cache_check.py` sets `LOCALAPPDATA` when `os.name == "nt"`.
- **One pdfmd for the whole run.** The test resolves `pdfmd` once (`command -v pdfmd`),
  hands that path to `plot_cache_check.py`, and prints which pdfmd and version it uses at
  the top. On Windows, Python's `subprocess` skips a bash shim and finds the first
  `pdfmd.exe` on `PATH`, which can be another version than the one bash runs. No change
  where `pdfmd` is a single executable.
- Checked on Windows 11 (Git Bash, Poppler 26.02 first on `PATH`). Not run on macOS or Linux.
- Not in this change: the symlink problem on Windows (parts mode), `fc-list` missing, and
  the plot-cache failure after a CSV edit (pdfmd).


## v1.28.25 — 2026-10-30
`.gitattributes` marks binary files as binary. A PDF was corrupted by a Windows checkout.
No change to any report.

- Found by the smoke test on Windows: `lualatex` and `xelatex` both failed with "reading
  image failed" on `assets/nu-logo-black.pdf`. The file in the working tree was 25669
  bytes, the blob in git 25237. Git decides "text" from the content, `nu-logo-black.pdf`
  has no NUL byte, so with `core.autocrlf=true` (Git for Windows' default) the checkout
  gave it CRLF line endings and its cross-reference table no longer matched. Every report
  build failed.
- `*.pdf *.png *.ttf *.otf *.zip *.dotx` are now `binary` (no conversion, no diff).
  Checked: after a fresh checkout the file is 25237 bytes and `git ls-files --eol` shows
  `w/lf attr/-text`. It was the only tracked PDF affected; the other PDFs, the PNGs and
  the TTFs contain NUL bytes and were never converted.
- Not covered: the data files `*.csv *.tsv *.jdx *.txt *.list` also get CRLF on a Windows
  checkout. If a check turns out to depend on their bytes, they can be listed as `-text`
  the same way.
- irspec's fallback style file needs its usual regeneration (the version string changed).

## v1.28.24 — 2026-10-30
`scripts/install.cmd`: the installer for Windows. `install.sh` stops on Windows instead of
saying "linked" for a copy. No change to any report.

- Found on Windows (Git Bash, no symlink privilege): `ln -s` silently makes a copy there.
  `install.sh` copied the whole package into `TEXMFHOME` and printed "linked"; a rerun
  then failed ("exists and is not a symlink") and `--uninstall` removed nothing.
- `install.cmd` (plain cmd, no PowerShell) finds `TEXMFHOME` with `kpsewhich` (falls back
  to `%USERPROFILE%\texmf` and says so when TeX Live is not on `PATH`) and pandoc's data
  directory from `pandoc --version` (falls back to `%APPDATA%\pandoc`). For the package
  folder it tries `mklink /D`, then `mklink /J` (a junction: no privilege, live), then a
  `robocopy` copy; for the CSL file it tries `mklink`, then `copy`. A copy gets a
  `<name>.nulabreport-copy` marker file beside it and a loud note to run the script again
  after every update.
- Safe to repeat: it replaces what an earlier run made (link, junction, or a copy with its
  marker) and refuses to touch anything else. `--uninstall` removes exactly those.
- The checks run from `%TEMP%`, so a package file in the current folder cannot make LaTeX
  look as if it found it.
- The closing hints are the Windows commands (`mklink`), and say that `metadata.yaml`,
  `nulab.bib` and `nulabreport.lua` must be links, not copies, and how to turn on
  Developer Mode so that `mklink` works on a file.
- `install.sh`: on MSYS/MINGW/CYGWIN it prints that Windows uses `scripts\install.cmd` and exits 1.
- `README.md`: a short Windows paragraph (install.cmd, TeX Live on `PATH`, the smoke test
  runs in Git Bash).
- Tested on Windows 11 without symlink privilege: install, rerun, `--uninstall`, a
  copy-only run (links forced to fail), a path with spaces and parentheses. Not tested:
  with Developer Mode on (`mklink /D`), with TeX Live missing from `PATH` (the `kpsewhich`
  fallback), and a folder that is not on an NTFS volume.
- irspec's fallback style file needs its usual regeneration (the version string changed).

## v1.28.23 — 2026-10-30
`.gitattributes`: scripts and sources are LF in every working tree, whatever git's
`core.autocrlf` is. No change to any report.

- Found on Windows: with `core.autocrlf=true` (Git for Windows' default) a checkout turned
  `scripts/install.sh` and `dependencies/smoke-test.sh` into files with CRLF line endings.
  bash tolerated it in one case; it is a standing risk (`set -uo pipefail\r` is an error
  in bash).
- LF is pinned for `*.sh *.lua *.py *.tex *.sty *.md *.yaml *.bib *.csl`; `*.cmd` is
  pinned CRLF (the Windows installer to come). Binary files (png, pdf, ttf, zip, dotx) are
  not matched. The ten CSV files in `examples/` that are stored with CRLF are not matched
  either, so nothing in the index changes: `git add --renormalize .` with these rules only
  shows the CSVs, and only because of a local `autocrlf`.
- Checked: `git ls-files --eol` lists the same index state before and after for every file
  the rules match (all `i/lf`).
- The version string bumps with it, so irspec's fallback style file needs its usual
  regeneration (`dependencies/make-irspec-excerpt.py`).

## v1.28.22 — 2026-10-27
`genchem-metadata.yaml` regenerated, and a rule so that it stays in step with `metadata.yaml`.

- Commit `b087212` (2026-10-26) added the `partial: true` key to `metadata.yaml` with a
  two-line comment above it and copied all three lines into `genchem-metadata.yaml` by
  hand; the generator drops that comment, so the smoke test's "genchem-metadata.yaml is
  out of date" check failed. Regenerated: the only change is the two comment lines removed
  (no setting differs).
- `CLAUDE.md`: after any change to `metadata.yaml`, run `scripts/make-genchem-metadata.py`
  and commit both together; the file is never edited by hand.
- irspec's fallback style file regenerated (it names the version).

## v1.28.21 — 2026-10-27
An IR spectrum no longer prints a negative y tick label that its data never reaches.

- The cause: peak labels hang below the trough, so the author sets `ymin=-20` to make
  room, and the axis then carried a tick (and a label) at -20 %T although the spectrum
  bottoms out at a few %T. The tick mark stays; only the number is dropped, for every
  negative tick, and only when the lowest y of the plotted trace is >= 0. A trace that
  does go below zero keeps its negative labels.
- The `ir` kind's `yticklabel` is `\Lab@ir@yticklabel`, which prints pgfplots' own
  `\axisdefaultticklabel` otherwise, so every other label is unchanged. pgfplots'
  `data ymin` is no use here (with an explicit `ymin` it is that `ymin`), so the trace
  minimum is recorded by a second, invisible `\addplot` of the same data with a
  `filter point` (`\Lab@tracemin`, defined only for the `ir` kind, called at the four
  trace sites). The visible trace is not touched: a filter on it would switch pgfplots'
  Lua backend off and move its anti-aliasing by a grey level.
- Each axis, each stack panel (reset after `\nextgroupplot`) and each overlay starts with
  an empty minimum; an empty minimum prints every label.
- Checked by pixel diff against v1.28.20: the four-panel `\irspectrumpage` of LR8 (2
  pages) is identical, and the LR8 appendix `\irspectrumcompare` differs only in the
  dropped "-20" glyph. A panel with negative data keeps its "-20" in either panel order.
- irspec's fallback style file regenerated.

## v1.28.20 — 2026-10-24
`metadata.yaml` turns on `subs: true` in `calc:` (pdfmd v3.30.8+), so a worked calculation
prints the expression twice: with the names, then with their values put in.

- `calc: {digits: 4sf, subs: true}`. `` `C = n / V = {ans}`{=} `` is now typeset as
  `C = n / V = 0.01500 / 0.02500 = 0.6000`; `{nosubs}` or `{subs:off}` in one line keeps
  the short form there. A lone name, an expression without names and a repeated `{ans}`
  get no extra copy. Checked through `pdfmd` with the key in `pdfmd-options:`. No report
  written so far uses `{ans}` after names, so none changes. With an older pdfmd the key is
  ignored and the calculation prints as before.
- `genchem-metadata.yaml` regenerated by `scripts/make-genchem-metadata.py` (`--check` passes).
- Not run: the smoke test (nothing but one metadata key changed).

## v1.28.19 — 2026-10-24
The package's top level is tidied: the four maintenance scripts moved into a new
`scripts/` folder. Files that reports link to by path (`metadata.yaml`,
`genchem-metadata.yaml`, `prelab-metadata.yaml`, `preamble.tex`, `nulabreport.lua`,
`nulab.bib`, `chemicals.tex`, `nu-labreport.csl`, `nulabreport.sty`,
`nulabreport-pdfmd.yaml`) did not move, so no existing report or `TEXMFHOME` link breaks.

- `install.sh`, `update.py`, `pack.py`, `make-genchem-metadata.py` → `scripts/`. Each
  finds the package folder as the one above itself. The commands are now
  `bash scripts/install.sh`, `python3 scripts/update.py status|pull|sync`,
  `python3 scripts/pack.py`, `python3 scripts/make-genchem-metadata.py`.
- A classmate who updates by `git pull` or `update.py pull` finds the old `install.sh` and
  `update.py` gone and the new ones under `scripts/`; nothing they wrote is touched
  (`chemicals.tex` and `nulab.bib` are still merged entry by entry).
- `pack.py`: `scripts/` is core (`install.sh`, `update.py` ship); `pack.py` and
  `make-genchem-metadata.py` still do not.
- References updated: the manual (§ install, § giving it to a classmate, § updating),
  `CLAUDE.md`, `docs/LOCAL-NOTES.md`, `dependencies/README.md`, the smoke test and
  `smoke-hash.py` (which now hashes `scripts/`).

## v1.28.18 — 2026-10-24
`metadata.yaml` turns pdfmd's inline calculator on at four significant figures, and
`genchem-metadata.yaml` is now generated from it instead of kept in step by hand.

- `metadata.yaml`, under `pdfmd-options:`: `calc: {digits: 4sf}` (pdfmd v3.30.0+; the
  calculator was already on by default, this sets the format of every result for every
  report that finds the file). With a comment on `{=}`, `{ans}`, `::: calc`, `{=3sf}` and
  `calc: off`. Checked through `pdfmd`: `` `n / 0.5`{=} `` prints 0.04054 under `4sf` and
  0.041 when the file says `2sf`.
- `make-genchem-metadata.py` (new, in the package folder, not packed by `pack.py`): writes
  `genchem-metadata.yaml` as every non-comment line of `metadata.yaml` with the
  `# tablestyle: grid` line uncommented, under a two-line header. One edit in
  `metadata.yaml` and one `python3 make-genchem-metadata.py` keep both in step; `--check`
  exits 1 when the generated file is out of date, `--print` shows it.
- `genchem-metadata.yaml` therefore lost its own comments (they are in `metadata.yaml`)
  and now carries every key the main file has. Two that it lacked are new for a GenChem
  report: `stamp: store: file` (the BUILD NOTES block lives in `.backups/report.hst`, not
  in the report) and `backup:` (`.backups`, dashed names). Nothing else differs.
- Smoke test: a check that `genchem-metadata.yaml` is what `metadata.yaml` generates.

## v1.28.17 — 2026-10-24
A table's identifier now becomes a `\label`, so `\cref{tbl:id}` prints "Table N" instead
of `??`. Found writing CHEM220L LR5: `{#tbl:id}` on a table was accepted and silently
dropped.

- `nulabreport.lua`, `Table()`: when the table carries an identifier (`{#tbl:id}` on a
  pipe table's caption line, `{#tbl:id}` or `id="tbl:id"` on a pdfmd `.csv` div, or
  `{#tbl:id}` inside `caption="..."`), `\label{id}` is appended inside the caption
  argument — the form that already worked when typed by hand. The caption has stepped the
  counter by then, so the label takes the printed number, in both the booktabs path
  (`\caption`) and the grid path (`\LabCaptionOf`, after `labtabular`'s own
  `\addtocounter{table}{-1}`).
- `[text](#tbl:id)` needed nothing further: pandoc already writes an internal link as
  `\hyperref[id]{text}`, which now has a label to find.
- A table with an identifier but no caption gets no label (nothing steps the counter, so
  the label would name the previous table); the filter says so on stderr.
- A table without an identifier produces exactly the LaTeX it did before.
- Smoke test: `LR_sample.md`'s masses table is labelled and referred to with `\cref`; a
  new check asserts the text reads "Table N", not `??`.

Verified through `pdfmd --no-cache` (lualatex) on a six-table report (div id, id in the
caption attribute, raw `\label` in the caption, pipe table, `id=` attribute, no-caption
table) in both `tablestyle: booktabs` and `grid`: every `\cref` prints the number of its
own table. Full smoke test passed (126 ok, 0 FAIL; 721 s, parallel run).

## v1.28.16 — 2026-10-22
The "short tables are kept whole" limit (v1.18.0) is no longer hard-coded at 10 body rows;
a peer's report needed another number. Three ways to set it, strongest last:

- `tablekeep: N` in `metadata.yaml` or a report's front matter, for every table (`0` lets
  every table break). `nulabreport.lua` reads it in its Meta pass, like `tablestyle`.
- `pdfmd --table-keep N` or `pdfmd-options: {table-keep: N}` (pdfmd 3.30.2 and later, also
  in `pdfmd --setup`): pdfmd passes `-M tablekeep=N`, which wins over the metadata file.
  Command line, then `pdfmd-options`, then `tablekeep:`, then 10.
- On one table's caption line, which pandoc 3 reads into the table's attributes:
  `Table: Caption. {.keep}` (always whole), `{.nokeep}` (may break), `{keep=4}` (limit for
  this table). Verified that the attribute text does not leak into the printed caption.

Booktabs tables only. A `tablestyle: grid` table cannot be kept whole by this mechanism:
longtable puts its own break opportunity after every `\hline` row (`\LT@sep`), and `\*`
and a penalty after the rule were both tried and still split a 4-row grid table 3 / 1.
Left as it was; the manual says so.

Verified through `pdfmd --no-cache` on a page-straddling 4-row table: default,
`tablekeep: 0/2/10`, `{.keep}`, `{.nokeep}`, `{keep=2}`, `{keep=4}`, and the pdfmd
flag/option against a `tablekeep:` in the metadata. Nothing to change in a report that
does not set it.

---

## v1.28.15 — 2026-10-21
`nu-labreport.csl` now prints "Retrieved <date>, from <URL>" for every web source that has
an access date (`urldate` in the bib), whether or not the entry also has a year. The style
took the APA rule literally and printed the date only for sources with no `issued` and no
`status`, so an entry such as `pubchem-qca-lr4` (`year = {2026}`,
`urldate = {2026-10-21}`) showed the URL alone. The CHEM220L LR3 grader asked for "the
dates of access for web links" and said the next report would lose 3 marks. The condition
in the `source-DOI-URL` macro is now `<if variable="accessed">`. Books, and any source
without a `urldate`, are unchanged; a source with a DOI still shows the DOI only.

Verified with `pandoc --citeproc` on four entries (a PubChem and a Fisher SDS entry with
`urldate`, `crc97` and `harris2010` without): the first two end with "Retrieved October
21, 2026, from https://…", the two books are unchanged.

Also in this version, `genchem-metadata.yaml`'s `pdfmd-options` gets
`csv: {rows: 30, cols: 10}` (pdfmd v3.27.2+). Tables read from a CSV file were cut at
pdfmd's default of 10 rows by 7 columns, so a larger results table lost its last rows or
columns in the PDF. A `rows=` / `cols=` set on the table itself still wins. Nothing to
change in a report.

---

## v1.28.14 — 2026-10-19
`scheme=word`'s cross-reference and citation colour is no longer a literal `black` in the
scheme: it reads the new `\LabBodyColour` (default `black`), the colour of running text by
name, so `\renewcommand{\LabBodyColour}{...}` in `preamble.tex` changes both.
`\LabBodyColour` is only read by those links; it does not recolour the body text. No
change to any render (the default is the same colour).

---

## v1.28.13 — 2026-10-19
The captions of `\prelabphysical` and `\prelabhazards` tables are now above the table,
like every other booktabs table (they were below). Both environments were first built by
copying `chemicalstable`, whose Word-grid table has its caption below (`\LabCaptionOf`
after `\end{longtable}`); the 2026-09-21 fix that gave them booktabs rules did not move
the caption. It is now a real `\caption{...}\\` as the longtable's first row, the way
`labtabularbt` and `nulabreport.lua` put it, with `\LTcapwidth` at `\linewidth` (the
tables span the text width), and the `\addtocounter{table}{-1}` correction and the
`-0.4\baselineskip` that went with the caption below are gone. `chemicalstable` (the Word
grid) keeps its caption below. Nothing to change in a report.

Verified on a prelab built with `pdfmd --no-cache` (`prelab-metadata.yaml`, one
`\prelabphysical` and one `\prelabhazards`): both captions centred above their tables,
numbered 1 and 2; looked at the render.

---

## v1.28.12 — 2026-10-19
`scheme=word` (the genchem default) now colours links the way a Word document does.
Cross-references (`\ref`, `\cref`) and citation markers are plain black text, no longer
the footer badge's maroon; only an external address (`\url`, `\href`, a URL in the
bibliography) is coloured, in Word's own hyperlink blue `#0000FF`, and underlined. This
was the one place a genchem PDF differed from the departmental Word form printed to PDF.
`black` and `gold` are unchanged (all three kinds still follow `\LabLinkColour`,
`nuirred`).

How: `\LabLinkColour` is split into `\LabRefColour`, `\LabCiteColour` and `\LabUrlColour`,
which `nulabreport.sty` §12's `\hypersetup` now reads (`linkcolor`, `citecolor`,
`urlcolor`); each defaults to `\LabLinkColour`, `\Lab@scheme@black/gold` put them back to
that, and `\Lab@scheme@word` sets black, black and `LabWordLink`. The colour is measured,
not recalled: the `Hyperlink` character style of the departmental `CHEM101L LR.dotx`,
`CHEM211L LR.dotx` and `office/nulabreport-reference.dotx` is `w:color 0000FF` with
`w:u single`, and the theme's `hlink` is `0000FF` (not the `0563C1` of a stock Office
2013+ theme). The underline is a `\hyper@linkurl` wrapper around lua-ul's `\underLine`
(LuaLaTeX only, as pinned in `metadata.yaml`; on another engine the address is coloured,
not underlined), switched by `\Lab@urlunderline`, which only `scheme=word` turns on.
lua-ul draws it through the line, so a wrapped `\url` keeps its line under both pieces.

The rule's position is STIX Two Text's own underline (`post` table: position -78,
thickness 51 of 1000 per em, read with fontTools): `top=-0.078em, bottom=-0.129em`.
lua-ul's default sits deeper and deepened the last line of a paragraph by 1.6 pt, moving
everything after it (measured on a test paragraph with an underlined link at its end:
175.29 pt without underline, 176.9 pt with the default rule, 175.29 pt with this one).
Change both numbers if `mainfont` changes.

Verified on a genchem test report built with `pdfmd --no-cache`: `[1]`, `[2]`, "Table 1"
and "Section 2" are black; a long PubChem address wrapping across two lines is blue with a
line under both pieces; an inline `[link](...)` likewise; line positions on the page are
identical to the build without the underline. Looked at in 300 dpi crops.

---

## v1.28.11 — 2026-10-19
A scheme pasted from mol2chemfig that contains a wavy ("either" stereo) bond failed with
`Package pgfkeys Error: I do not know the key '/tikz/mcfwavy'`. mol2chemfig writes that
bond as `-[,,,,mcfwavy]`, which chemfig hands to TikZ as a path option, and defines the
style `mcfwavy` in its own preamble; here nothing defined it. `nulabreport.sty` §11
(Chemistry) now defines it with mol2chemfig's own values (`decorate`, `snake`, amplitude
0.4 mm, segment length 2 mm, pre/post length 0 mm), right after the `\setchemfig`
settings, and loads `decorations.pathmorphing` explicitly (the snake decoration lives
there; pgfplots happened to load it already). Nothing to change in a report: a mol2chemfig
scheme works without extra setup.

Verified: a one-line document with `\chemfig{A-[,,,,mcfwavy]B}` gives the error above on
v1.28.10 and compiles on this version with a wavy bond drawn, looked at in a 400 dpi crop.
Only that was run: no smoke test (neither `--quick` nor the full run) and no check was
added for it.

---

## v1.28.10 — 2026-10-16
The eight IR scripts (`spa_tool.py`, `spa_peaks.py`, `jdx_tool.py`, `ir_digitize.py`,
`ir_organize.py`, `ir_corr.py`, `absorbance_to_transmittance.py`,
`absorptivity_to_absorbance.py`) moved to the public `irspec` package (`~/dev/py/irspec`,
command `irspec`, 0.1.0). The files at the old paths in `tools/` now only forward to it,
so every old command line, HOWTO recipe and `import ir_digitize` (`spectrum_digitize.py`
uses its helpers) keeps working: with `irspec` installed or on `PYTHONPATH` they run its
code; without it they run the previous copies, kept in the tracked `tools/_superseded/`,
and print one note on stderr. Patch bump (shipped files other than the `.sty` changed;
nothing a report is written with did). Not in irspec: `palleros_figs.py`,
`spectrum_digitize.py`, `gc_tool.py`, `tlc_contour.py`, `scan_clean.py`, `parse_vqud.py`.

Verified: irspec's differential test (16 commands) with `tools/_superseded/` as the oracle
and the forwarding files as the subject, both with irspec importable and without it, byte
for byte; the same on the author's LR6 reference folders (WebBook, SDBS: CSVs identical to
the hand-run recipes) and a Palleros IR figure. The smoke test has an "IR tools
forwarding" section (runs under `--quick`): each forwarding file's `--help` equals
irspec's module (the `_superseded` copy when irspec is absent) and `spectrum_digitize`
still imports `ir_digitize`'s helpers; mutation-checked. Also in this release, test
infrastructure only: the smoke test skips what has not changed
(`dependencies/smoke-hash.py`: a whole run when nothing it reads changed, and each of the
three slow sections when its own inputs did not; `--force` overrides) and the plot-cache
check builds its uncached documents side by side with the cached chain (full run 445 s,
was 644 s). The manual's Tools section says where the scripts went; its title page and
version table (1.28.4 until now) are at 1.28.10. irspec's fallback `irspec-ir.sty` was
regenerated from this version.

---

## v1.28.9 — 2026-10-15
Comment-only: nine `% >>> irspec-excerpt:NAME` / `% <<< irspec-excerpt:NAME` marker pairs
in `nulabreport.sty` (the `\definecolor{nugold}` line, `\labsetup`, the landscape
environment, the `\LabCaptionSkip` length and default, `\LabIfSet`, the bare-captions
block, section 15, section 15b). Nothing is compiled differently: a one-spectrum document
built with the full package before and after the markers is identical (0 differing pixels,
`pdftoppm -r 100`).

What they are for: `irspec`, the public IR-spectra tool being split out of `tools/`
(`~/dev/py/irspec`), builds standalone spectrum PDFs with the real package when it is
installed and with a fallback, `irspec-ir.sty`, when it is not. The fallback is
**generated, never copied by hand**: `dependencies/make-irspec-excerpt.py` cuts the marked
regions out of this file (it fails if a marker is missing, duplicated or out of order;
`--check PATH` compares a regeneration with a committed copy). The region list was found
by compiling, not by searching: a first scan said section 15 needed only two macros from
outside itself, and the real list is nine regions, because the bare-caption footer, the
landscape page-register swap, `nugold` and `\labsetup` come with it. Generated excerpt vs.
full package, same preamble (STIX Two, unicode-math, babel British, microtype): 0
differing pixels on LR7's phenacetin-crude spectrum. If you edit near a marker, rerun the
generator and commit the excerpt in the irspec repo too.

---

## v1.28.8 — 2026-10-14
`\LabScanFigure` height cap is a setting: `\labsetup{scanheight=0.95\textheight}` (default
`0.85\textheight`, so existing reports are unchanged). Scans taller than about 1.28 times
their width were stopped by the cap and printed narrower than the text block; with the
setting they fill the full text width and keep their proportions. Used first by CHEM101L
LR5 (page ratios 1.35 to 1.41, which the old cap held to about 94 % and 90 % of the
width).

---

## v1.28.7 — 2026-10-13

A report's PDF now carries what a rebuild needs of this machine. `metadata.yaml`,
`prelab-metadata.yaml` and `genchem-metadata.yaml` set `bundle-packages: true`
(nulabreport.sty, its logos, `chemicals.tex`, and `nulabreport-pdfmd.yaml`, which tells
pdfmd the title-page keys and the picture-cache names) and `attach-csl: true`
(nu-labreport.csl, or the style the document names, when it cites); pre-labs and General
Chemistry reports also `attach-source: true` and `strip-comments: false`, as the Organic
reports had. Checked with pdfmd 3.28.38: a PDF's source restored into an EMPTY home folder
(no `~/Library/texmf`, no pdfmd config, no Pandoc data folder) rebuilds to the same pages.
Cost: about 90 KB a PDF (the package packs 3:1, the style 6:1, the logos 8 KB and 25 KB);
`pdfmd report.pdf --restore` then needs nothing of the author's tree except the fonts. Set
`bundle-packages: false` / `attach-csl: false` in a report's own `pdfmd-options` to opt
out.

---

## v1.28.6 — 2026-10-13

`nulabreport-pdfmd.yaml` has a `picture-cache:` block: the names this package uses for
pdfmd's picture cache (`LabPlotCacheDir`, `LabPlotRender`, `.plotreq`, `Lab@pc@wd/ht/dp`).
Until pdfmd 3.28.37 pdfmd itself defined them; it names no package now, so a package that
began before the protocol had neutral names says its own here. Nothing in the package
changed: with pdfmd older than 3.28.37 the cache works as before, with it the file must be
beside `nulabreport.sty` (the install already puts them together).

---

## v1.28.5 — 2026-10-13

The author asked for the cache to hold "exactly what the real document has" and liked that
two schemes of a pre-lab may fall on different pages. Measured first: on the Pre-lab 7
(two scheme files, seven pages) the schemes were about a third of a rebuild (17.9 s
against 11.8 s without them, wall clock; 24 s of CPU against 17 s with the cache below).

### Added

- **Chemfig schemes are cached like plots** (section 15b; needs pdfmd >= 3.28.35, which defines `\pdfmdCacheVersion` 3; with an
  older pdfmd, or no cache, nothing changes).
  - **The unit is one `\schemestart ... \schemestop`**, not the file it sits in: text, rows and page breaks around it
    stay live, so two schemes still fall on two pages (Pre-lab 7, pages 5 and 6).
  - **Its `\chemmove` arrows belong to it** (they point at its named atoms `@{name}`), so scheme and arrows are one
    picture, which pdfmd typesets twice (TikZ's `remember picture`; a request may ask for `@@runs=2@@`).
  - **What the key covers:** the text between the two commands, the layout the plots use, the font, and every setting
    chemfig keeps (`\setchemfig`, `\setcharge` and the delimiters), read from simplekv's own storage, so a key that a newer
    chemfig adds is in it too: editing `atom sep=` before a scheme redraws that scheme and no other.
  - **Typeset inline as ever:** a scheme with a `~` (chemfig reads it under a catcode a macro argument no longer has),
    a `%` or `#`, or inside a colour.
  - **Replays what a scheme leaves behind, and keeps its overflow** (the same pdfmd): chemfig keeps the greatest depth
    of the molecule names so far in a global (`\CF_dpmax`; `\chemnameinit` sets it), which a later scheme reads, so the
    context starts from its value and a stored picture hands back its end value (`\pdfmdCachePost`); and the standalone page
    is the box plus 56 pt on every side, shifted back when included, because a label raised above the box (LR1-2's
    `\chemabove{N}{H}`) is ink the box does not hold.
  - **Checked against the real reports** (scratch copies of LR1-2, LR3, LR4-5, LR6 and Pre-lab 7; the first try, on LR1-2,
    found both of the faults above): with schemes cached the PDF is the one without them, to the pixel on every page of LR3,
    LR4-5, LR6 and Pre-lab 7 (28, 29, 14 and 7 pages) and with 5 pixels on one page of LR1-2. The attached source and the
    `--merge` file carry each scheme's TeX and are the same with and without the cache. A warm rebuild of the Pre-lab 7
    costs 29% less CPU. `dependencies/plot_cache_check.py` has the cases (plain, named atoms with their arrow, a `~`, a
    colour, a changed `\setchemfig`) and fails on any word or picture that differs.
- **The cache's names are pdfmd's now** (`\pdfmdCacheDir`; `\LabPlotCacheDir` stays, as an
  alias, which this file still tests, so pdfmd 3.27.28 to 3.28.33 cache the plots as
  before).

## v1.28.4 — 2026-10-12

The author compared LR6 built two ways: the book's PNGs, and the redraws with the new plot
kinds. The MS was "perfect" and the ¹³C "decent", but the ¹H redraw did not look like the
book. The book draws an integral curve over each multiplet, its rise standing on the
lines. The tool took the curves out and never drew them back, so the main axis showed
short lines whose heights were wrong: the 3 H group at 7.38 ppm stood lower than the 1 H
doublet at 7.71. Two other asks came in the same round. Can plots be resized like IR, by
width as well as height? And can they be resized relatively ("y-30% x-90%"), leaving every
report as it is?

### Added

- **`integrals={csv}` on `\labplot`**: a ¹H figure's integral curves, drawn black over the trace as the book draws
  them.
  - The CSV holds the curves one after another, with a `nan` row between them (`unbounded coords=jump` turns each
    into a gap).
  - It is drawn after the trace and before the labels.
  - `\labstack` ignores the key, with a warning, as it does `inset=`.
  - The key is part of the plot cache's state (`\Lab@pc@state`).
- **`spectrum_digitize.py nmr` writes the curves out** (`integral_curves`) as `NAME_integrals.csv` beside `--out`,
  and `--tex-out` adds the `integrals=` key.
  - A hook-and-flat integral is drawn as its hook (each column's mean row), then its rise as `strip_integrals`
    followed it, then its flat.
  - An S-curve or an arc is drawn as its ink path.
  - Each curve is simplified to within 0.75 px.
  - The labels keep clear of the curves, ymax covers them, and `--overlay` draws them in blue.
  - Curves are drawn only when every integral was found whole: no axis had ink taken out by `drop_floating`.
    - Drawn: Figs. 22.4, 21.6, 21.12, 21.15, 21.18 and 21.21.
    - Not drawn: 21.9 and 15.3, where they would be broken pieces. The run prints why.
  - `--no-integral-curves` measures the integrals but does not draw them.
- **`xsize=`/`ysize=` on every plot macro**: the width and height as a fraction of what they would otherwise be,
  e.g. `\labplot[kind=ms, xsize=0.9, ysize=0.3]`.
  - They are short names (`\pgfplotsset` styles) for pgfplots' `x post scale`/`y post scale`, so they work the same
    on every kind, stack, overlay and inset. Tick labels and text keep their size.
  - A fraction, because `%` starts a TeX comment.
  - Unset, nothing changes.
  - Checked that neither name was already a pgfplots or TikZ key.
  - Already possible before, now documented: `width=`/`height=` as absolute lengths, or relative to the page
    (`width=0.9\linewidth`).
  - The default 14.5 cm is about 91 % of the report's text width, not margin to margin.

### Fixed

- **A label's "not moved sideways by the fan" test compared floats with `==`**, so 2.31
  came back from mm and ppm as 2.3100000000000005 and missed its upright place. It is now
  `abs(lx - x) < 1e-6`. It mattered only once the integral curves came in: Fig. 21.6's
  2.31 is then placed upright between its integral (17 %) and the inset above it, not
  lifted over the inset on a leader running up the whole plot.

### Effect on existing output

- The ¹³C outputs of all nine Palleros figures (29 files) are byte-identical.
- ¹H: the integrals CSV and the `integrals=` line are new. Three figures' labels moved off
  their integrals: 21.6's 2.31, both of 21.18's, and 21.21's 4.00. Every other list and
  every inset list is byte-identical.
- No report changes: a call without `integrals=`, `xsize` or `ysize` is drawn as before.
  - LR6 (a copy, with the book's PNGs) built with v1.28.3 and with v1.28.4 is pixel-identical on all 15 pages.
  - Every example PDF is pixel-identical to the same source built with v1.28.3, apart from `spectra-demo`'s ¹H
    page. Three demos whose committed PDFs were older differ by their build date and pdfmd's label seeding. Rebuilt
    from source with both versions, `latex-quickstart` is identical.
- Smoke test: four new checks.
  - Fig. 22.4 writes five curves, and they are drawn (more black ink than the same call without the key).
  - `integrals=` on a stack warns.
  - `xsize`/`ysize` give the same picture as `x`/`y post scale`, at 60 % × 40 % of the default.
  - 105 ok, 0 failed (1007 s).

## v1.28.3 — 2026-10-12

The author reviewed v1.28.2's ¹H redraws and flagged four figures. Two had integral curves
drawn as solid bars: Fig. 21.9 ("really wrong") and Fig. 15.3 ("working really wrong on
integrals"). Fig. 22.4 had a "solvent" mark the book does not have, and Fig. 21.18's lines
did not look like the book's. Only `tools/spectrum_digitize.py` changed, plus its docs,
the demo and one smoke check; the `.sty` carries only the version.

### Fixed

- **Integral curves the finders cannot pair are taken out of the trace** (`drop_floating`). This covers an integral
  that is dashed, one that runs off the top of the figure, and one drawn over an expansion inset, where the finders do
  not look.
  - Before: v1.28.2 traced these as spectrum. A column's whole ink height is the trace there, so each curve became a
    bar from the curve down to the spectrum. On Fig. 15.3 that was the 6.83 integral between 7.07 and 6.90 ppm; on
    Fig. 21.9, the integrals over all three insets.
  - Now: in each column, the lowest ink (and ink stacked on it with gaps of at most 2 pens + 2 px) is the spectrum.
    A floating piece above it is dropped when all of these hold:
    - it is wider than 2 pens + 4 px, or flatter than it is tall;
    - most of its columns are no taller than 2 pens + 2 px (a stroke, not a leaning tall line: Fig. 21.21's TMS);
    - it never falls, left to right, by more than 3 pens + 2 px. An integral only rises (Fig. 15.3's wobbles
      10 px); the top of a broad line rises and falls.
  - Applied to ¹H axes only (under 30 ppm); every ¹³C output is byte-identical.
  - The seven ¹H figures that already passed give byte-identical CSVs, peaks and multiplets.
  - Figs. 21.9 and 15.3 now pass the redraw check: 9 of 9, against 7.
  - New smoke check: a synthetic trace with a line, its broken-off tip, a rising integral piece over the baseline, and
    a broad line with an integral passing under its top. Only the integral piece may go.
- **An inset's pen when an integral runs over most of it.** Fig. 21.9's insets read 57 and
  77 px, against a 4-px stroke, because the 20th percentile of column heights is no pen
  there. When an inset reads more than twice the main axis's pen, it now takes the
  commonest single-run length, at most the main's. The pen is also kept after the floating
  ink is dropped.
- **¹H solvent search: 0.04 ppm, not 0.02.** Fig. 15.3's CHCl₃, which the book marks,
  reads 7.28 and was missed. The line found must still not lie under an integral (Fig.
  21.6's 7.29/7.31 para-H).

### Changed

- **The 22.4 demo leaves its CHCl₃ line unmarked** (`--solvent-style none`), as the book
  does. The book marks some solvent lines (Figs. 21.15 and 15.3) and not others (22.4,
  21.3), and their heights do not tell them apart: 21.15's marked line is 2 % of the
  tallest, 22.4's unmarked one 1 %. A height threshold was tried and dropped, so this is a
  per-figure choice, now in the docstring, the help and the manual. The manual's example
  carries the flag.

### Known, not fixed

- **Fig. 21.18's 8.04 line is drawn no taller than its TMS.** The book's integral climbs
  straight up over the line from 20 % to 90 % of the height, and the line's top cannot be
  told from the integral's stroke. A rule that put the climbed stretch back was tried and
  dropped: it also stretched one line of Fig. 22.4's 6.45 doublet up to its integral's
  top, where the inset shows the two lines equal.
- **Fig. 21.9:**
  - Short integral pieces wedged between close lines still show.
  - The =CH integral reads 394 px against the hand's 226 (its upper end lies inside the vinyl inset's box).
  - Worse than v1.28.2: the PhCH= doublet now takes its lines from the cleaned inset and reads J 10.8 Hz (v1.28.2,
    from the main axis: 15.4; hand: 16.3). The piece of integral left inside the left line's outline pulls that line's
    foot reading 0.02 ppm to the right.
  - The drawing is usable, the multiplet table is not.
- **Fig. 15.3:** the integrals are unchanged by this release: 0.86 / 1.71 / 1.86 / 2.07 /
  3.14 / 3.09 H against 1 / 2 / 2 / 2 / 3 / 3, plus a 0.27-H group at 1.97 ppm on two
  impurity bumps (which takes its share of the 13 H).

## v1.28.2 — 2026-10-11

The author asked for ¹H on every Palleros figure, an optional integral in the labels, and
the book's own layout: the zoomed insets drawn inside the plot, as the default.

### Added

- **`inset={...}` on `\labplot`** draws an expansion inside the plot:
  `inset={csv=..., box={left,bottom,right,top}, peaks={...}, options={...}}`, repeatable.
  - `box` gives the corners of the inset's plot rectangle in the main axis' own units.
  - `options` holds the inset axis' own pgfplots keys.
  - The inset is a second axis of the same kind, sized with `scale only axis` to fill the box, with `\scriptsize`
    tick labels and its own peak labels.
  - The corners are written into the main axis as literal numbers, with a catcode-12 colon (under `\ExplSyntaxOn`,
    `:` is a letter and TikZ did not see `axis cs:`).
  - The insets are part of the plot cache's key (`\Lab@pc@state`).
  - A `\labstack` given `inset=` ignores it, with a warning.
  - Without `inset=`, every existing demo renders pixel-identical to v1.28.1: 34 pages of IR, overlay,
    chromatogram, plot-kind, stack-page, IR-digitize and spectra demos.
- **`spectrum_digitize.py nmr --tex-out`** writes the whole `\labplot` call, which the report `\input`s, so nothing
  is pasted by hand. Insets go where the book has them by default (`--inset-layout figure`).
  - Each box is mapped from the figure through the main calibration.
  - The plot keeps the figure's proportions, so every axis shares one mm scale.
  - A line an inset shows is labelled only in the inset.
  - Main labels clear the inset boxes. If one doesn't fit, it goes upright over its line, then beside its top on a
    short arrow, then over the inset.
  - Label lengths follow their text.
  - `--inset-layout separate` gives the v1.28.1 form instead.
- **¹H**: integral curves are found, measured and taken out of the trace.
  - Found: the hook-and-flat kind; S-curves, arcs and curves that float free of the trace (by their free ends and
    the ink between them); and stepped curves, split at their plateaus but not between a doublet's halves.
  - Each multiplet's lines come from the inset that covers it.
  - `--mhz` gives J; `--protons` gives integrals in H.
  - `--multiplets-out` writes centre, range, multiplicity, J, integral and lines.
  - `--label-integrals` labels a multiplet as e.g. `7.71 (1H)`.
- **Rulers**:
  - `--show-rulers` lists and numbers the rulers, which sets the order of the `--inset` values: rows top to
    bottom, left to right.
  - Insets side by side are split into separate rulers.
  - When fewer inset rulers are found than `--inset` values given, the tool retries with shorter rulers, then with
    2-tick ones, and warns.
  - A `CHECK` line appears when a ruler's first major tick has no printed number, the trap behind four wrong scales
    so far.
- `examples/spectra-demo` writes and `\input`s every NMR call. It adds ¹H Fig. 22.4 in the
  book's layout, and Fig. 21.10 in both layouts.
- The manual covers `inset=` and ¹H, with two new crops. Smoke-test checks added:
  - Fig. 22.4's integrals against LR6's hand read-out;
  - the generated call builds, with both insets drawn;
  - `inset=` on a stack warns.

### Changed

- **The drawn trace is the centreline of steep strokes.** A line in an enlarged inset was
  coming out as a filled block. The ¹³C peak lists are unchanged.
- **Baseline and noise come from flat columns only.** An inset filled by one multiplet
  read 3 of its ~10 lines. The ¹³C lists are unchanged except camphor's merged 43.3/43.1
  line, 43.31 → 43.36.
- **The ¹H solvent match is tighter:** 0.02 ppm, never under an integral.

### Validated

On the nine Palleros ¹H figures, against the hand read-outs on file:
- **Fig. 22.4:** the integrals read 0.96/2.04/2.90/0.99/3.11 H against
  0.96/2.04/2.90/0.99/3.10, with both J within 0.1 Hz.
- **Fig. 21.6:** steps of 822/72/80 px against 818/74/80.
- **Fig. 21.12:** the aromatic split 312 | 597 px, against the hand's 2.3 | 4.2 H.

Seven of the nine pass every check. Known limits:
- Fig. 21.9 draws its integrals through its insets, and its =CH integral is wrong.
- Fig. 15.3 keeps a small impurity integral near 7.0 ppm in its trace.

The full list is in the tool's docstring, sec. 4.

### Corrected

- **v1.28.1's clipped-line evidence was never read.** It cited "published benzophenone
  shifts (CDCl₃: 196.7, 137.5, 132.4, 130.0, 128.2), from an RSC supporting-information
  file". Those values came from a web search's summary, and both RSC files return 404. The
  one source actually read is Xu et al., *Molecules* 2023, 28, 3031, compound 4f: 196.6,
  137.4, 132.3, 129.9, 128.1, in DMSO-d₆ rather than CDCl₃. It still favours reading below
  the cut (the tool's clipped lines carry the figure's own +0.2 ppm offset), but it is
  weak evidence. The manual, docstring and tools guide now say so.

---

## v1.28.1 — 2026-10-11

The author's review of v1.28.0: the MS drawing was right; the ¹³C labels were good but
crowded; the solvent mark the book prints ("solvent" with an arrow) was missing; and
labels should be able to sit at their peaks' own heights, as the IR labels do.

### Added

- **Callout entries in the `fan` label style.** An entry with an empty `knee_y`
  (`x/apex_y//label_x/label_y/text`) draws upright text centred over an arrow to the
  line's top, the way the book marks its solvent. Entries with a knee are unchanged.
- **`spectrum_digitize.py nmr` label options:**
  - `--label-style follow` (new default) places each label just above its own line, 4 % over the trace beneath it,
    and fans a crowded group at that group's height.
  - `--label-style top` keeps v1.28.0's single row.
  - `--pitch` sets the closest two labels may stand; the default is now 3.8 mm (3.3 read as crowded).
- **The solvent mark** goes once at the centre of the solvent's lines:
  - `--solvent-style arrow` (default) is the book's callout. It is placed 4–12 mm to either side of the line, where
    its text clears the trace and every other label and leader. Fig. 21.7 needed this: benzhydrol's CH–OH line
    stands 0.9 ppm from the solvent, and the first placement sat on its label.
  - `label` gives a rotated label like the rest; `none` gives no mark.
  - `--solvent-label` sets the text (e.g. `CDCl$_3$`).
- **An expansion inset gets its own peak list** (`NAME_inset1.list`, beside its
  `NAME_inset1.csv`), so it can be drawn as a labelled second `\labplot` under the main
  one. This is the author's choice over `\labstack` panels or a box inside the axes (not
  built).
- **Documentation:**
  - Manual: a new subsection "Mass and NMR spectra" and a Tools subsection for `spectrum_digitize.py`, with three
    rendered crops (`docs/figures/make_figures.py`). The script count is corrected to fourteen.
  - `examples/spectra-demo.pdf` (`examples/tex/spectra-demo/`): four real Palleros figures, each shown as the
    original, what the tool found on it, and the drawing. It covers both label styles, the callout and an inset.
    `make.sh` holds every argument.
- **Smoke test:**
  - a probe that draws `kind=ms` and `kind=nmr` with straight, fanned and callout labels, reads every label back,
    and checks that the δ axis runs high to low;
  - `spectrum_digitize.py` on two of the demo's figures (7/7 printed m/z; 8/8 lines of a hand read-out, with the
    solvent marked).

### Decided

- **Clipped lines** (a line that runs off the top of the book's figure) are read just below the cut, as before.
  Checked against published benzophenone shifts (CDCl₃: 196.7, 137.5, 132.4, 130.0, 128.2, from an RSC
  supporting-information file):
  - the figure's unclipped lines read about 0.1–0.2 ppm high;
  - the tool's clipped readings (130.1, 128.3) show the same offset;
  - the flat-top hand readings (129.7, 128.1) were 0.1–0.3 ppm low.

---

## v1.28.0 — 2026-10-11

### Added

- **Two plot kinds, `ms` and `nmr`**, so the literature mass and NMR spectra that every CHEM212L report so far has
  pasted in as Palleros PNGs (LR1-2, LR4-5, LR6) can be drawn by the package from data, like IR and GC:
  - `\labplot[kind=ms]{csv}{peaks}{caption}` draws a stick spectrum (`mz,intensity`, relative abundance in %),
    with `ycomb` on every plot of the axis, so `\Lab@plotbody` and the stacks are unchanged. Labels use the `apex`
    style, with the m/z alone.
  - `\labplot[kind=nmr, ymax=...]{csv}{peaks}{caption}` draws a reversed δ axis with no y axis (`shift,intensity`;
    only relative heights mean anything in a digitized figure).
- **A third label style, `fan`** (`\labdefineplotkind{...}{trough|apex|fan}{...}`). NMR
  lines stand a fraction of a millimetre apart (methyl cinnamate's 130.5, 129.1 and 128.3
  ppm are 1.6 mm apart on the printed axis), so the labels are spread along the top, as a
  spectrometer prints them. Each label is joined to its line by a leader that bends at a
  knee. One entry is `x/apex_y/knee_y/label_x/label_y/text`. Every position is decided by
  the script that found the peaks, as with the other two styles. The `plot-unknown-kind`
  error names it.
- **`tools/spectrum_digitize.py`** (`ms`, `nmr`) reads a spectrum published only as a picture and writes the CSV, a
  peak table and the ready-to-paste peak list:
  - calibration from the tick marks (a fitted grid, values given as `FIRST:STEP`, never read by OCR);
  - MS: integer-m/z alignment, fused sticks split, labels touching a stick told apart from neighbours;
  - NMR: rulers followed through the scan's bends and breaks, expansion insets on their own ruler, solvent and TMS
    lines flagged.

  Its docstring holds the method, the provenance of every figure and the validation:
  - MS Figs. 15.5 and 22.12a: 7/7 printed m/z labels found.
  - ¹³C Figs. 22.5 and 21.13: 8/8 lines within 0.11 ppm of the hand read-outs.
  - Fig. 21.10's inset: 6/6 within 0.02 ppm.
  - Fig. 21.16's printed 19.85/19.22 read as 19.84/19.24.

### Verified

- Five existing demos (IR single and overlay, chromatogram, plot kinds, stack pages)
  render pixel-identical to v1.27.11.
- Full smoke test: 94 ok, 0 failed.

### Not yet

- The manual's Tools section and kinds documentation, an `examples/` demo and smoke-test
  checks for the new kinds follow in the next patch, with the solvent annotation and a
  height-following label option the author asked for in review. ¹H spectra come after
  that.

---

## v1.27.11 — 2026-10-11

### Changed

- **The plot cache is on**: `cache: {aux: true, plots: true}` in `metadata.yaml`, `genchem-metadata.yaml` and
  `prelab-metadata.yaml`, at the author's request. Each plot is stored as a PDF and included instead of being drawn
  again for as long as everything it was drawn from is unchanged, each checked before every build:
  - the package;
  - the preamble;
  - the engine;
  - TeX Live's packages;
  - the SHA-1 of every file the plot read (its CSV, the package's own files in `~/Library/texmf`).

`pdfmd --no-cache` skips both caches for one build. The safeguards came with pdfmd
3.27.28, made for this change after checks on copies of LR4-5 and LR3. Before it:
  - building three other documents threw a report's plots away;
  - a part built alone drew its plots again;
  - a `tlmgr update` or a change to the vendored chemfig kept the old plots.

  An older pdfmd still builds correctly with this setting, with those gaps.

  LR4-5 with pdfmd 3.27.28:
  - every word of the cached build sits where it does in the uncached one (0 of 12315
    words moved by more than 0.05 bp), and the pages differ as pictures only by
    anti-aliasing;
  - 98 s with no cache, 55 s with the `.aux` files, 30-45 s with both;
  - the first build after a package change draws every plot again: about 140 s, once.
- `metadata.yaml`'s cache comment and the manual's "The plot cache" paragraph say so; the
  manual's numbers are the ones above.

## v1.27.10 — 2026-10-10

### Changed

- **A part built alone (`pdfmd report#discussion`) prints the full report's numbers for the parts it leaves out.**
  `metadata.yaml`, `genchem-metadata.yaml` and `prelab-metadata.yaml` set `pdfmd-options: {seed-labels: draft}`
  (pdfmd 3.26.0+). pdfmd then has LaTeX run once over the whole report without writing a PDF and takes the numbers
  from that pass. Without it, pdfmd counted them from the source text, which cannot see what the package numbers in its
  own macros (`\chemicals`, the plots, schemes in `\input` files). Checked on copies of LR3, LR4-5 and the
  split-report demo against that LaTeX pass (pdfmd 3.27.19):
  - a reference to the Chemicals table printed "Section 3";
  - LR3's own tables came out as 1-5 instead of 2-6, its equations one too low;
  - LR4-5 had "(Figure 1a, Equation (5))" for "(Figure 2a, Table 3)";
  - the demo's Discussion had "(Section 4, Results)" for "(Table 1, Results)".

The pass costs part of a build: on LR4-5 the Discussion took 82 s instead of 35 s, against
135 s for the whole report (pdfmd 3.27.22). `--seed-labels off` skips it for one build,
and references into other parts then print as `??`.
- **The rebuild cache is on**: `cache: {aux: true}` in the same three files, at the
  author's request. An unchanged report is typeset in one engine pass instead of two or
  three. `pdfmd --no-cache` skips it for one build. The plot cache (`plots: true`) stays
  off unless set.
- Manual: "What a partial build is" and "Faster rebuilds: the cache" describe both. The
  timing paragraph no longer quotes seconds that the pass changes. The troubleshooting
  entry for `??` in a part is rewritten, and a new one covers a wrong number (a copied
  `metadata.yaml` without the line). The manual PDF is not rebuilt.
- Split-report demo: the scaffold's comment, the Discussion and the Workup no longer say a
  part built alone prints `??`.

### Tests

- `smoke-test.sh`:
  - The partial build of the demo's Discussion must print "(Table 1, Results)" and no `??`. Before, it expected `??`,
    which failed since pdfmd 3.26.0.
  - `--seed-labels off` must bring the `??` back. With a pdfmd older than 3.26.0, the old `??` check runs instead.
  - Every build uses a cache folder inside the test's own work folder (`XDG_CACHE_HOME`), now that `metadata.yaml`
    turns the cache on. The cache checks still get a cold folder of their own.
  - The two reference builds (the full report and the one-file copy) run with `--no-cache` when pdfmd has it.
  - One date for the whole run (`SOURCE_DATE_EPOCH` with `FORCE_SOURCE_DATE=1`). The demo prints `\today`, and a run
    that crossed midnight failed "the cached build's text is identical" by the date alone.
  - Each Python section first checks that `python3` has what it imports (`need_py`), and says so in a FAIL line.
    When a Homebrew upgrade left `python3` without numpy, the "check" section printed a traceback and dropped 11
    checks with no FAIL line.

## v1.27.9 — 2026-10-10

### Changed

- `metadata.yaml`: CSV tables (`::: {.csv file=...}`) show up to 30 rows and 10 columns
  before they are cut, instead of pdfmd's 10 x 7
  (`pdfmd-options: {csv: {rows: 30, cols: 10}}`, pdfmd 3.27.2+; older pdfmd ignores it).
  With pdfmd 3.27.4+ a cut table keeps its first and last rows and columns, with an
  ellipsis between them, and the note under it says how many it shows. A block's own
  `rows=`/`cols=` still win.

## v1.27.8 — 2026-10-09

### Changed

- `metadata.yaml` (the pdfmd settings every report finds): the build record and the source now live beside the
  report instead of inside it.
  - `stamp: {store: file}` (pdfmd 3.25.8+): the BUILD NOTES block is no longer written into `report.md`; compiles,
    restores and notes go to `.backups/report.hst`. `pdfmd report --history` lists them; an older report's block is
    moved once with `pdfmd report --history-to-file`.
  - `attach-source: true` with `strip-comments: false` (pdfmd 3.25.13+): every report PDF carries its merged source
    (Markdown, metadata, preamble, the bibliography entries it cites, `tables/*.csv`) with comments and the YAML
    files' own text, so `pdfmd --restore report.pdf` writes back a folder that is byte-identical to the original
    apart from the photographs/spectra, which a plain attach does not store (`bundle: true` would).

## v1.27.7 — 2026-10-09

### Fixed

- The Word/OpenDocument route (`office/nulabreport-office.lua`): the form block (Name /
  Date Performed / Experiment No. / Title of Experiment) now has the grid of the LaTeX one
  — the Experiment No. rule is as short as there (it had taken the whole column), the Name
  rule stops before a gap, and "Date Performed:" sits after it; the title label spans the
  first two columns like its wider box in `\LabTitleBlock`, and the experiment number is
  centred on its rule.
- A partial build (`pdfmd report#results`) has no cover in a Word file either (the form,
  the title page), as in the PDF since v1.27.6; `partial-title: true` brings it back.
  Together with pdfmd 3.24.21 this makes `pdfmd -e soffice report#results` work.

---

## v1.27.6 — 2026-10-08

### Changed

- A partial build (`pdfmd report#results`, `pdfmd parts/45-results.md`) no longer draws
  the cover — the form block, the title page or the prelab title block — so the page
  starts at the part. `nulabreport.lua` takes `title` out of the metadata when pdfmd marks
  the build `pdfmd-partial` (Pandoc calls `\maketitle` only when there is a title; the
  style uses `\@title` nowhere else) and keeps it as `title-meta` for the PDF properties.
  `partial-title: true` in the front matter keeps the cover; a full build is unchanged. (A
  `\renewcommand{\maketitle}` through `header-includes` was tried first and does not work:
  the `-H` files pdfmd passes replace that key.)
- Manual §4.21 says so; the smoke test checks that a part has no cover and the full report
  still has one.
- The smoke test is faster (was 14.4 minutes, all sections in sequence): `--quick` skips
  the three slow sections (parts mode, templates and snippets, the plot cache) for the
  edit loop, and in a full run those three run in the background side by side with the
  rest; `--serial` restores the old order. A failure in a background section is recorded
  in a file, since it cannot set the parent's flag.

---

## v1.27.5 — 2026-10-08

### Fixed

- The Word file's colour scheme follows the PDF's instead of "every course but genchem is
  black": `nulabreport-office.yaml` reads the same `\LabScheme{...}` / `scheme=...` of the
  preamble (pdfmd >= 3.24.14, `pick:`), so a QCA report set to `\LabScheme{word}` keeps
  the maroon box and the brown logo, and `gold` has its olive box and gold logo
  (`office/nulabreport-logo-gold.png`).

---

## v1.27.4 — 2026-10-08

### Added

- **The chemicals table is native in Word** (pdfmd >= 3.24.10): `nulabreport-office.lua`
  builds `\chemicals{...}{caption}` as an editable table from the report's own library
  (the `\DeclareChemical` entries of the `chemicals.tex` its preamble `\input`s): the
  PDF's column widths, bold header, per-call `key[form]` second lines, a merged m.p./b.p.
  cell for `mpbp`, a repeating header row, the caption below. It was a picture. A grid
  table (`tablestyle: grid`) has the PDF's tight padding.

---

## v1.27.3 — 2026-10-08

### Added

- **`nulabreport-pdfmd.yaml`** beside the `.sty`: the front-matter keys of the report
  (`experiment`, `group`, `course`, `section`, `instructor`, `performed`,
  `unknown`/`unknowns`) and the macros they fill (`\LabExperiment`, ...) are now this
  package's own statement, read by pdfmd (>= 3.24.9), not a table inside pdfmd. pdfmd
  keeps its built-in copy for older installs of the package; a report builds identically
  either way.

---

## v1.27.2 — 2026-10-08

Word output again (pdfmd v3.24.8): the tables and the page number.

### Fixed

- `nulabreport.lua` rewrote every Pandoc table into raw LaTeX whatever the output, which
  Word has no use for: the table was drawn as a picture. The rewrite is for LaTeX only now
  (as `FixDisplaySpacing` already was); for Word the table stays a table and
  `nulabreport-office.lua` styles it: booktabs rules with the caption above, or the grid
  with the caption below (`tablestyle: grid`), bold header cells, a gap after it. The PDF
  is unchanged.
- The page number of the black scheme (every course but genchem) was black on the black
  box: it is white.

---

## v1.27.1 — 2026-10-08

Word output, after reading the six reports page by page.

### Fixed

- The Word header and footer carried the template's brown raster logo and maroon
  page-number box for every course; all but genchem now get the black logo and box the PDF
  has (`office/nulabreport-logo-black.png`, colours replaced per course option in
  `nulabreport-office.yaml`).
- The form's labels wrapped ("Experi-ment No.", "Title of Experi-ment:"): the columns are wider.
- The cover's dates are anchored to the foot of the page, as in the PDF.

---

## v1.27.0 — 2026-10-08

A report built to Word (`pdfmd report.md -o report.docx`, pdfmd v3.24+): the department's
template, house headings, cover or form and the report's own figures, equations and
tables, for when an instructor asks for a `.docx`. The PDF stays the primary output;
nothing in the LaTeX side changed.

### Added

- **`office/`**: `nulabreport-office.yaml` (which of the template's styles pdfmd's
  headings, text and captions take; the course's footer wording per option
  `orgchem`/`genchem`/`qca`/`biochem`; a page of its own for the `titlepage` cover),
  `nulabreport-reference.dotx` (the CHEM211L departmental template: logo header,
  page-number footer, heading and caption styles) and `nulabreport-office.lua` (the cover
  or the Name / Date Performed form from the front matter and
  `\LabCourse`/`\LabInstructor`, the house headings "I. INTRODUCTION" and "Purpose:",
  `[pre-lab N]`/`[in-lab N]`, the Figure/Table caption paragraphs). pdfmd finds them
  beside the `.sty`; no setting in a report. Equations, `\ce`, `\si`, references, figures
  and the chemicals table come from pdfmd itself (native Word where possible, otherwise a
  vector picture LaTeX draws in the report's own preamble).

### Fixed

- `nulabreport.lua`'s `FixDisplaySpacing` ran for every output format and turned a display
  equation into a raw LaTeX block, which a Word (or HTML) writer drops: the equation
  vanished. It now acts for LaTeX only.

---

## v1.26.4 — 2026-10-08

Dates, found comparing the two CHEM220L LR2 reports (title-page and plain).

### Fixed

- **A report mixed three date spellings** — `\today` printed "8th October 2026",
  `performed:` was typed "17 September 2026", the plain form "17.09.2026" — because
  the package printed whatever string it was given. Dates are now parsed and
  re-set in the layout's own style: long ("17th September 2026", what British
  babel's `\today` prints) on the title page, numeric ("17.09.2026") on the plain
  form and the prelab byline. Recognised: `\today`, D.M.YYYY, D-M-YYYY, YYYY-M-D,
  "17 Sept 2026", "September 17, 2026", lists ("15.09.2026 and 22.09.2026",
  "20 and 27 August, and 3 and 10 September 2026", "17,24.09.2026") and ranges
  ("17-24.09.2026"). A month or year shared by neighbouring dates is written once.
  Day first; `D/M/YYYY` is deliberately not parsed (ambiguous) and, like
  anything not wholly made of dates ("Fall 2026", "TBD"), is printed untouched.
  Same result under lualatex, xelatex and pdflatex. New key `\labsetup{datenorm=
  auto|long|numeric|false}`; `false` restores the old print-as-typed behaviour.
- **The plain form's "Date Performed" showed `date:`** (the submission date)
  and ignored `performed:`. It now shows `performed:` when set, else `date:`. The
  title page is unchanged: `performed:` is Performance Date, `date:` Submission Date.
- **A long date overflowed the plain form's 1.00 in date field.** It is now cut at
  a space (never inside d.m.y) and continues on the next line, in the slot Group
  would occupy; with a Group set it takes extra rows under the date and the build
  warns. A date that fits is pixel-identical to v1.26.3.

### Notes

- `chemicals.tex`, `nulab.bib`, `metadata.yaml` edits committed just before this
  carry no entry of their own.
- Smoke test: conversion table, performed-over-date, wrapping, warning, `datenorm=false`.

---

## v1.26.3 — 2026-10-07

Filter fix, found restoring a lab report from its PDF.

### Fixed

- **A report ending in a bare `# References` printed the heading unnumbered
  ("REFERENCES", not "VIII. REFERENCES") on the first build.** Any trailing
  block fixed it, even a lone `<!-- -->` comment or the BUILD NOTES block pdfmd
  adds after a build, so a second build looked right and the bug looked
  transient. Not a LaTeX or `.sty` problem and invisible in a diff of the
  generated text: pdfmd passes `--citeproc` *before* `--lua-filter`, and when a
  document ENDS in a heading citeproc appends the bibliography Div right after
  it and gives the heading the `unnumbered` class (pandoc's rule for a trailing
  heading; reproduce with `printf '# A\n\n[@k]\n\n# References\n' | pandoc
  --citeproc --bibliography x.bib -t latex` -> `\section*{References}`).
  Needs a citation to appear (no citation, no bibliography Div, no mark).
  `nulabreport.lua` gained a pass, `NumberReferencesHeading`, that removes the
  class from a level-1 heading directly before the `refs` Div. Consequence:
  `# References {-}` is not honoured; `secnumbers=none` still turns numbering
  off for every heading.
- Regression check in `dependencies/smoke-test.sh`: the same text with and
  without a trailing comment must give `\section{References}` in the LaTeX
  pandoc hands the engine, and "II. REFERENCES" in the built PDF.

## v1.26.2 — 2026-10-06

Tools only. **Version number set by the author:** the work adds two modes to
`ir_digitize.py` and a new script, which the tools guide would call a minor
bump; the author chose a patch bump (+0.0.1) as none of it is a major tool.

### Added

- **`ir_digitize.py --palleros`** (`--layout palleros`): IR spectra from the
  Palleros textbook (Units 21-22 plots). Levels the scan's tilt from the x axis
  line (0.18-0.28° measured on Figs. 21.2 / 21.11), calibrates both axes from
  the tick marks (`--x-ticks`, `--y-ends`; linear axes and the 2:1 change of
  scale at 2000 cm⁻¹), keeps the one connected blob that is the trace (the
  vertical band labels are separate blobs). Flags: `--x-ticks`, `--y-ends`,
  `--blob-frac`.
- **`ir_digitize.py --omnic`** (`--layout omnic`): full-screen OMNIC
  screenshots. Traces the pure-red line, calibrates from the grey axes' black
  ticks, reads the tick values with tesseract and accepts them only if most
  labels lie on one arithmetic progression (`--x-first/--x-step/--y-first/--y-step`
  as the fallback). Follows the axis line past the last major tick.
- **`--check` accepts bare wavenumbers** (`"1717.2,1636.4,..."`) and
  **`--peaklist`** prints the `\irspectrum` peak argument from the checked
  (printed) positions, using `spa_peaks.assign_label_y`.
- **`tools/palleros_figs.py`**: `page` / `auto` / `crop` / `build`. Extracts
  the 1-bit JBIG2 ink mask of a page from the Palleros scan, proposes crop boxes
  from the captions, crops (optional `--rotate`, `--deskew`/`--angle`), and
  rebuilds a whole set from a `figures.tsv` manifest.
- **`examples/digitize-demo`** (built to `examples/digitize-demo.pdf`): both
  modes end to end on four real spectra (Palleros Figs. 22.3 and 21.2, two
  OMNIC screenshots): original image, traced curve drawn back on it, an
  enlarged detail and the `\irspectrum` plot; `make.sh` regenerates the CSVs.

### Changed

- **Thick pens are traced by their centreline.** Palleros's pen is ~7 px. The
  thin-pen rule (both ends of every column's ink) makes each of the 7 columns
  across a steep stroke span the whole stroke, so the polyline zigzags and the
  plotted curve is jagged and thick. For pen >= 4 px the curve is now the middle
  of the trimmed run, with the tip used at spike tips; one point per column.
  SDBS and OMNIC (thin pens) are untouched.
- The redraw check allows half a pen width of reach, and the peak-check
  tolerance is half a pen for a thick pen.
- **`--align`** (default on for `--palleros` with `--check`): the plotter's ticks
  and pen path are offset by a few pixels, by a different amount per figure
  (4.2 px Fig. 22.3, 2.9 px Fig. 21.2, 0.4 px Fig. 21.11); x is shifted by the
  median offset of the troughs from the printed band positions, and the shift
  and scatter are printed. `--no-align` switches it off.

### Verified

Against the figures' own printed band positions. Palleros (tolerance half a
pen, after `--align`): Fig. 22.3 10/11, median 0.9 cm⁻¹, max 3.6 (the broad
2949 band unresolved); Fig. 21.2 7/7, 0.5 / 1.3; Fig. 21.11 5/7, 0.2 / 1.5
(two labels unresolved, scatter 6.3 cm⁻¹, probably misread in the JBIG2 scan);
redraw recall/precision ≥ 0.989. **Fig. 22.3's last band is printed 767.6, not
787.6**: an earlier thin-pen build "confirmed" 787.6 against a shallow trough,
the centreline finds the deep spike at 766. OMNIC screenshots against OMNIC's
own peak labels: acetaminophen 22/22, median 1.7 cm⁻¹, max 2.7; phenacetin
21/21 of the labels listed, median 1.0, max 3.5 (about one screen pixel,
2.4 cm⁻¹). Rebuilding the Palleros PNGs from `figures.tsv` matched the
hand-made ones pixel for pixel except 32 pixels in the levelled Fig. 22.5.
Known limits are in the module docstrings (`--palleros` %T is the plot's own
scale; the JBIG2 scan sometimes garbles a printed digit).

---

## v1.26.1 — 2026-10-06

Tools only (patch): a new script and three `jdx_tool.py` fixes, from adding
NIST QUANT-IR's gas-phase MTBE spectrum to LR6's WebBook figure.

### Added

- **`tools/absorptivity_to_absorbance.py`.** QUANT-IR files carry
  α = A/(c·L) in (µmol/mol)⁻¹m⁻¹ (~1e-3), not an absorbance. The tool
  multiplies by c·L (`--cl`, or `--peak-a A` to scale the strongest band to
  A; the file states neither c nor L, so none is invented) and writes both
  house CSVs. The plain CSV is then run through `absorbance_to_transmittance.py`
  (figures are %T only). Verified: output max equals `--peak-a`, band ratios identical
  to the input.

### Fixed

- **`tools/jdx_tool.py`** accepts `XUNITS=CM-1` and the QUANT-IR y-unit; splits
  values whose only separator is a sign (`23130-61334`, plain JCAMP, not
  ASDF; never at an exponent's sign); and writes extra y decimals when the
  whole spectrum is < 0.01 (4 decimals left ~12 levels). Verified on
  1634-04-4: 3527 points = NPOINTS, max y = MAXY; ethyl acetate,
  cinnamaldehyde and benzophenone conversions are byte-identical to before.
  One point near 575 cm⁻¹ is ambiguous in that file (first line has an extra
  value); the checksum-drift warning is expected.

---

## v1.26.0 — 2026-10-04

The plot cache: the macros that draw whole plots can reuse a stored PDF of a
picture they have drawn before (pdfmd v3.18.0, `cache: {plots: true}` or
`--cache-plots`). **Inert unless pdfmd defines `\LabPlotCacheDir`**: with it
undefined nothing new is defined, so every normal build is exactly what it was.

### Added

- **`nulabreport.sty` §15b.** `\Lab@plotbody` (single plots and `\labplot`),
  `\Lab@stackbody` (stacks and `\irspectrumpage`, whose fitting loop draws
  the same stack at several heights) and `\Lab@overlaybody` are wrapped. A key
  is the md5 of the macro's name, its arguments, the layout it reads (text
  height and width, line width, font size, float fractions) **and the three
  variables the call's own keys set before the body runs** (`trace color`,
  `label color`, `overlay colors`: found by testing, an overlay with a
  non-default palette otherwise shared the default one's entry). A hit
  includes the stored PDF at its natural size inside a box given the
  stored width, height and depth; a miss typesets as before and appends the
  call to `\jobname.plotreq` for pdfmd to render. A call containing a bare `%`
  or `#` is never cached. LuaLaTeX only.
- **`dependencies/plot_cache_check.py`**, run by the smoke test: uncached vs
  cached vs cached-after-a-CSV-edit, plus plots that differ only in colour;
  every word must sit within 0.05 bp and every page must match as a picture.
- Manual §4.21: what the cache is and is not, how to switch it off for one
  build or wipe it, and the plot cache's safeguards.
- `CLAUDE.md`: build with `--no-cache` when working on the package.

### Measured (LR4-5, 29 pages, lualatex, the author's Mac)

80 s plain; 28 s with `cache.aux`; 15 s with `aux` + `plots` (12 plots stored,
first build 125 s including 36 s storing them). The cached PDF's words are
within 0.05 bp of the plain build's: 0 of 12,312. The Appendix alone: 15.2 s a
pass, 6.0 s with its plots cached. Checked on purpose: patching a string in
`nulabreport.sty` with a warm cache showed up in the next build, in one pass;
editing a CSV redrew exactly the plots that read it; a `trace color` or
`overlay colors` set only by the call's keys gave the right picture.

### Where it differs from the plain build

Not bit-for-bit: the same words at the same positions, but the thin axis
lines anti-alias differently when rasterised, because they now sit inside an
included page. At 600 dpi no pixel differs by more than 120/255, 0.2 % differ by
more than 40.

### Replaces the `external` experiment of v1.25.3

TikZ's `external` library (the generic route) still does not work here, as
recorded below; the cache above draws each plot in a standalone job of its own
at the size measured on the real page, which avoids both problems.

---

## v1.25.3 — 2026-10-04

The rebuild cache (pdfmd v3.17.0), documented and tested; report templates
in parts and a snippet library; a plot-caching experiment recorded as not safe.

### Added

- **`metadata.yaml`: `# cache: {aux: true}`, commented out** (the author's
  call whether to switch it on; `pdfmd --cache` tries it for one build). With
  it, an unchanged LR4-5 rebuilds in 28 s instead of 80 s, with identical
  text, and a part built alone resolves references into parts left out and
  keeps its section/figure/table/equation numbers from the last full build.
- **Smoke test, "cache"** checks: the cached build's text equals the
  Pandoc-run build's, a second build is one engine pass, a part built alone
  has no `??` and keeps "V. DISCUSSION". Run against an isolated
  `XDG_CACHE_HOME`.
- Manual §4.21: the cache, and why plots are not cached.

### Templates in parts, and snippets

- **`templates/CHEM212L/parts-dummy|parts-empty/`, `templates/CHEM220L/parts-dummy|parts-empty/`**:
  a report folder in the layout the package expects (scaffold `report.md`,
  `parts/`, `metadata/` with the real `preamble.tex` and links to the shared
  files), with placeholder prose and one example of each construct, or the
  headings only. The orgchem sections follow LR1-2 and LR4-5 (Theory, Purpose,
  Techniques, Procedure; Questions; Appendix), the qca ones LR2 (Purpose,
  Theory, Techniques; Procedure; Calculations). The earlier
  `templates/CHEM212L/split/` is replaced by these. **`templates/new-report.sh
  COURSE [dummy|empty] DEST`** copies one into a new folder and makes the links
  as absolute paths into the package (relative ones break when a folder is
  copied). All four were built.
- **`templates/snippets/`**: sixteen paste-ready files (Chemicals table,
  equation/reaction, table, photo figure, scheme from a bare `\input`, `\irspectrum`,
  compare/overlay, `\irspectrumpage`, chromatogram, titration curve, the
  normal curve with its 95 % confidence interval from CHEM220L LR2, a `.moved`
  block, citations and footnotes, a landscape page, TLC plates, a structure beside
  its paragraph), and
  `check.sh`, which builds them all into a throwaway report from the package's
  own example data. The smoke test runs both the templates and the snippets.

### Tried and not adopted: caching the plots with TikZ `external`

On the LR4-5 Appendix (17 panels, 7 pages) with `\tikzexternalize` and
`-shell-escape`: 104 s cold, 6.0 s per pass warm, against 15.2 s per pass
without. It works mechanically with `\labplot`/`\irspectrumpage`, but the
result is **not** the same document: (1) the sub-job that compiles a plot
also ships out the page furniture, so the university logo and the footer
rule appear inside the figure PDF (single `\irspectrum` figures too);
(2) the page-filling stack macros size their panels from page state the
sub-job does not have, so the panels of a stack come out several times
taller and spill off the page (pages with a stack differ from the baseline in
~40,000 pixels). Neither is fixable without editing the plot code in
`nulabreport.sty` §15, which the author asked not to risk, so nothing was
changed. If it is ever picked up: suppress eso-pic furniture and fix the page
state in sub-jobs first, name plots by a hash of arguments plus CSV contents
(external's md5 covers the code, not the data file), and compare every page
as pixels before trusting it.

---

## v1.25.2 — 2026-10-04

Reports can be written in parts: a front-matter-only `report.md` plus a
`parts/` folder, one file per section, built by `pdfmd` v3.16.0 as one document
or a part at a time. Motivation: a 1,800-line single file is slow to edit, and
every build recompiled every plot (about 80 s for LR4-5, of which pandoc is 0.8 s
and the rest LaTeX). The package changes are small; the work is in `pdfmd`.

### Added

- **`metadata.yaml`: `pdfmd-options: {parts: auto}`.** Inert for a report with
  no `parts/` (or `sections/`) beside it, so every single-file report builds as
  before (checked: LR4-5's generated LaTeX is byte-identical with and without).
  A report folder whose `metadata.yaml` is an old *copy* (LR1-2's is) needs the
  line added by hand; one that links to the package's has it already.
- **`templates/CHEM212L/split/`** (replaced in v1.25.3 by `parts-dummy/` and
  `parts-empty/`): the CHEM212L template as a scaffold plus seven parts.
- **`examples/tex/split-report-demo/`** (built by `build.sh` to
  `examples/split-report-demo.pdf`): cross-file `\ref`/`\cref`, a `.moved` block,
  a root-relative `\input` from inside a part.
- **Manual §4.21, "Writing a report in parts"**: layout, rules, the build
  commands, what a partial build cannot do, splitting an existing report,
  and two troubleshooting entries.
- **Smoke test, "split-file reports"**: the full build equals the same text
  built as one file (text compared), `report#discussion` and a part's path both
  build under the right name without touching `report.pdf`, left-out references
  print as `??`, and an unknown section name fails. Skipped without
  pdfmd >= 3.16.0 or `pdftotext`.

- **Section selection details** (pdfmd 3.16.0): `report#discussion+appendix`
  joins sections (`+` or `,`), built in report order whatever order they were
  typed; a name in two top-level sections is an error; `--split-depth N` cuts
  subsections into folders of parts. A bare `\input{tex/...}` line (no
  `{=latex}` fence) works from a part, also in the smoke test; the demo has a
  folder part (`25-procedure/`) exercising both.

### Changed

- **`nulabreport.lua`: a partial build with `.moved` blocks no longer stops.**
  The filter used to fail when a `moved` Div had no `# Appendix` to receive it;
  now, when `pdfmd` sets `pdfmd-partial` (a part built alone), it places the
  moved text at the end, before the references, and says so on stderr. A full
  build keeps the strict error.

### Measured (LR4-5 on the author's Mac, lualatex)

Whole report 80 s. One part on its own: Materials 9 s, Chemicals 12 s,
Calculations 10 s, Conclusion 10 s, References 10 s, Introduction 15 s,
Questions 13 s, Discussion 25 s, Appendix 30 s. About 9 s of every build is
LaTeX loading the package and fonts, so the saving per part is bounded below;
the sections that cost most are the ones with the IR plots.

---

## v1.25.1 — 2026-10-04

`examples/` no longer litters: the sources move into one folder and one
script builds everything.

### Changed

- **`examples/tex/` holds every source** (the `.tex` files, the markdown demo,
  the CSVs, `gc/`, `tools-walkthrough/`, the `metadata.yaml`/`nulab.bib`/
  `nulabreport.lua` symlinks, now `../../`); the old `examples/tex/` fragment
  directory is `examples/tex/tex/`, so `\input{tex/scheme-demo.tex}` in the
  markdown demo still follows the real per-course convention. The surface of
  `examples/` is the PDFs, `README.md` and `build.sh`. Moves are `git mv`, so
  history follows the files.
- **`examples/build.sh`**: builds all thirteen PDFs (twelve demos plus the
  `headings=latex` variant of `latex-quickstart`) with `latexmk -lualatex`
  inside `tex/` (`pdfmd` for the markdown demo, `-usepretex` for the
  headings variant), deletes `.aux/.log/.out/.toc/.fls/...` and pdfmd's
  `backup/` (only if the run created it), and moves each PDF to `examples/`.
  `--no-cleanup`, `--no-move`, `--list`, or demo names to build a subset; a
  failure prints the end of that log, the rest still build, exit status 1.
  The tools-walkthrough publishes as `tools-walkthrough.pdf`.
- The smoke test, `docs/figures/make_figures.py` (including its
  build-a-missing-PDF fallback), the manual's source paths, both READMEs and
  CLAUDE.md follow the move.

### Fixed

- `examples/latex-quickstart-latexheadings.pdf` and
  `examples/tools-walkthrough.pdf` were stale: the first was 4 pages against
  3 from a fresh build of its own recipe (the v1.24.2 package gives 3 too, so
  not a regression), the second had been built with xelatex and Latin Modern
  rather than the package fonts. Both rebuilt; `ir-spectrum-demo.pdf` had
  never been committed and now is. The manual's `headings-latex` figure is
  regenerated from the fresh PDF.

---

## v1.25.0 — 2026-10-04

Overlay mode: several spectra on one axis, each in its own colour, with its
peak labels in the same colour — the reactant-over-product figure of the
reference report (OCh LR#1, printed p. 8) — and colour keys on every IR macro.

### Added

- **`[overlay]`, a third optional argument** on `\irspectrumstack`,
  `\irspectrumcompare`, `\labstack` and `\chromatogramstack`:
  `[opts][placement][mode]`, mode `stack` (the default — every existing call
  means what it did) or `overlay`. Panels are written exactly as for a stack,
  so a figure flips between the two by changing one word. An overlay is one
  plain axis built like `\irspectrum` (14.5 × 9.5 cm, the kind's own keys, no
  `groupplot`, no stack y-label shift); `\irspectrumcompare` therefore drops
  its 6.2 cm panel height in overlay mode.
- **`\irspectrumoverlay[opts][placement]{panels}{caption}`**, a wrapper
  around `\irspectrumstack` with the mode set to `overlay`. Placement defaults
  to `[H]`, like `\irspectrum` (one 9.5 cm axis, printed where it is written),
  not the stack's `[t]`; `\irspectrumstack`/`\irspectrumcompare` with
  `[overlay]` keep `[t]` unless told otherwise.
- **Colour keys**, taken out of any option list by l3keys (like `kind=`) so
  pgfplots never sees them: `trace color` (the line; default `nuirred`),
  `label color` (peak labels *and* their leader ticks; default unchanged —
  plain text, grey ticks) and `overlay colors` (the palette, default
  `black,nuirred`, trace *i* gets entry *i*, labels follow their line).
  `trace color`/`label color` also work on `\irspectrum`, `\labplot`,
  `\chromatogram*`, and per panel of a stack or overlay (`\irpanel{csv}{trace
  color=…}{peaks}`), where they win over the palette.
- **One axis, one set of axis options.** In an overlay the call's options and
  the *first* panel's options are the axis's; a later panel's axis options are
  ignored with a package warning (a `ymin` for one trace's labels would
  silently override another's). More traces than palette entries repeats the
  palette with a warning.
- `examples/ir-overlay-demo.tex` (+ `ch1_shifted_demo.csv`, synthetic, `ch1`
  minus 18 %T, only to have a third trace); manual §4.7 with two rendered
  figures; `docs/figures/make_figures.py` crops `ir-overlay`,
  `ir-overlay-three`.
- `dependencies/smoke-test.sh`: a check on what the PDF *draws* — text-show
  operations are attributed to the fill colour in force and the count of
  nuirred ones must be exactly 15 for the overlay demo (and 0 for
  `ir-spectrum-demo.tex`, which names no colour), plus a nugold stroke.
  Checked by mutation: a palette of `nuirred,nuirred` gives 26 and fails.

### Fixed (bugs found while building this, all in code written for it)

- **pgfplots builds an `\addplot` — and replays `\draw`/`\node` with `axis cs`
  — only at `\end{axis}` (or the next `\nextgroupplot`).** A colour kept in a
  macro was therefore read *after the last trace*: the first overlay came out
  with every line and label in the last trace's colour. Colours are now
  `\expanded` at the point of use (`\Lab@irpeak`, `\Lab@apexpeak`, the overlay
  and stack-panel `\addplot`).
- **A macro in a pgfkeys *list* is read as one key name**, not expanded:
  `\draw[\Lab@tickcol]` is fine (a colour is a key), `\Lab@labkeys` holding
  `text=nuirred` or an axis-options macro was "unknown key `/tikz/text=nuirred`".
  The first panel's keys reach `\begin{axis}` through `\expandafter{…}`.
- **`\nextgroupplot` closes the previous panel's TeX group**, so a value set
  before it was reverted — panel 2 silently inherited panel 1's colours. The
  pick now follows `\nextgroupplot`, and the per-panel key values are global.
- `\irspectrumcompare` already used all nine macro arguments, so its third
  optional could not be added in place: it is two stages, the optionals baked
  into a local `\Lab@compare` (parking them in macros fails — a float
  placement in `[…]` is not expanded: "Unknown float option").

### Verified

- **No change to anything that names no colour.** `ir-spectrum-demo`,
  `stack-page-demo`, `chromatogram-demo` and `plot-kind-demo` (13 pages: single,
  compare, stack, `irspectrumpage`, chromatograms, titration/UV-Vis) built
  with v1.24.2 and v1.25.0 at 150 dpi are pixel-identical (0 of 13 differ).
  Smoke test passes (all engines, plots, prelab, peer, overlay checks).
- A real `pdfmd.py` build (lualatex, `STIXTwoText-Bold` embedded) of a
  markdown report calling `\irspectrumoverlay` and `\irspectrumcompare[][H][overlay]`
  from `{=latex}` fences builds and numbers both figures.

---

## v1.24.2 — 2026-10-04

One command now takes a raw IR session folder to a finished PDF.

### Added

- **`tools/ir_organize.py`.** Files a loose instrument dump into `SPA/`,
  `jdx/` and `other/`, writes `csv/` + `plain/{stem}_plain.csv` for every
  `.SPA`/`.SPG`/`.jdx`, builds `ir_<dd-mm>.md` in the peer-share layout and
  runs `pdfmd.py` on it. Built entirely on `spa_tool.py`, `jdx_tool.py` and
  `spa_peaks.py` (no parsing of its own); idempotent; never overwrites;
  `--dry-run` previews the moves.
  - **Peaks live in `manifest.json`**, as `"peaks": [[wavenumber, label_y], ...]`
    written back by the first auto-pick. Pairs are used verbatim, a bare
    wavenumber snaps to the nearest local band, deleting the key re-picks. The
    `.md` is always regenerated from the manifest. Verified: an unedited
    round-trip reproduces the `.md` byte for byte; edit, add and delete were
    each exercised and the manifest restored.
  - Tested on LR6 `own-29.09` (6 SPA) and on WebBook `.jdx` (one Transmittance,
    one Absorbance). Known limit: the Absorbance auto-picker can miss a band
    at the plot edge; override `prominence`/`threshold` per entry.
- Manual: Tools section gains an `ir_organize.py` entry; the end-to-end
  workflow (A) now points at it.

---

## v1.24.1 — 2026-10-02

A way to keep text in a report without leaving it in the reader's path.

### Added

- **`moved` blocks in `nulabreport.lua`.** A pandoc Div of class `moved`
  (`::: {.moved #mv-id title="..." reason="..."}`) is replaced in place by one
  cross-reference paragraph ("The remainder of this discussion is given in
  [title], since reason."; the title is not repeated and there is no page
  number by default, but a `stub=` template may add `{page}`, a `\pageref`), and its contents are emitted
  unchanged, in document order, as `## Supplementary discussion {#app-moved}`
  at the end of `# Appendix` (before `# References`), one `###` subsection per
  Div, titled by `title` and anchored by the Div's id. The stub wording is the
  single `MOVED_STUB` template at the top of the new block in the Lua, and a
  Div may override it with `stub="..."`. A Div whose first block is a heading
  lets that heading move with the text. No `moved` Div: the pass returns
  nothing and the document is untouched. A Div with no id, no title, or no
  `# Appendix` heading fails the build with a message. Manual: §"Text kept
  in the report but moved to the Appendix".
  - Known limit: citeproc runs before Lua filters, so citation numbers
    (first-appearance order in the CSL) are fixed before text moves. A source
    first cited inside a moved Div keeps its early number.

---

## v1.24.0 — 2026-09-30

Markdown and plain-LaTeX reports now come out identical, the manual shows
what its commands produce, and the examples were rebuilt with the fix.

### Fixed

- **A report written directly in LaTeX did not look like the same report
  built from markdown.** Diagnosed by measurement, not by the obvious
  suspect: the same body (pandoc output, Lua-filter tables included) was
  compiled under (a) pandoc's own preamble and (b) a plain preamble, and
  compared page by page at 100 dpi. They differed on every text page; adding
  pandoc's layer one piece at a time removed it: `unicode-math` with
  `\defaultfontfeatures` (mono scaled to the x-height, TeX ligatures) and
  `microtype` (basicmath protrusion) cut the difference most,
  `\emergencystretch=3em` then British `babel` hyphenation (pandoc's
  `lang: en-GB`) removed the rest. The Lua filter was *not* the main cause;
  it accounts for the tables only (below). With the layer in place the three
  pages of the CHEM212L template body differ by **0 pixels** from the markdown
  build, title page included.
  - New "standalone defaults" block (`nulabreport.sty` §0, after
    `\ProcessOptions`) does what pandoc's template does, **only when pandoc is
    not the source** (pandoc's template always defines `\tightlist` before
    header-includes are read, so its absence is the test). It also sets the
    house fonts (STIX Two Text, JetBrains Mono) exactly as `metadata.yaml`
    does. `nostandalone` package option switches it off; a `babel`/`microtype`
    the document loaded first is respected; pdfLaTeX gets `T1`/`utf8` only.
  - **Order matters, and was bisected:** with the font set by a later
    `\labsetup{mainfont=...}` instead of before `chemfig`/`mhchem` load, the
    reaction display came out about 1 px taller than the markdown route's
    (font set before the package: 0 px; after: 25,000 differing pixels on a
    page). So the house fonts are applied up front and `\labsetup{mainfont}`
    is only for changing them.
  - Also loads `amsmath`/`amssymb` *before* `unicode-math` (the other order is
    "Command \eth already defined"), `bookmark` and `xurl` after `hyperref`, and
    provides `\tightlist`.
  - `\ifPDFTeX`/`\ifLuaTeX` are now defined (iftex loaded) *before* the
    conditional that contains them: while TeX skips a false branch it must
    already know they are conditionals, or the nested `\fi` count is wrong (this
    made `nostandalone` fail until fixed).
  - Verified on lualatex, xelatex and pdflatex, with and without
    `nostandalone`. Now a smoke-test check (skipped where STIX Two Text and
    JetBrains Mono are not installed): the same body through both routes, page
    count and text layout identical.
- **The templates' tables** used `labtabularbt{lr}` without the `[c]` the
  Lua filter emits, so a hand-written table sat left-aligned with a wider
  caption than the markdown one. The three `report-latex.tex` templates now
  use `labtabularbt[c]`, and their bracketed placeholder paragraphs are italic
  like the markdown ones.
- **`examples/*.pdf` rebuilt** with the layer (`chemicals-demo` now wraps its
  columns properly instead of overprinting them, and runs to 2 pages); the
  previous PDFs are in `backups/pre-v1.24.0-examples/`.

### Added

- **Rendered figures in the manual** (`docs/figures/`, 24 of them): what
  `\chemicals`, `\irspectrum`, `\irspectrumcompare`, chromatograms, plot
  kinds, stack pages, the peer-share handout, `\procstep`, the pre-lab tables,
  equations, both title layouts, both heading styles and the three colour
  schemes actually produce. Each is a **vector PDF** crop (text stays text, sharp
  at any zoom; 0.8 MB in all, against 2.6 MB as 200 dpi PNGs) of a page the
  package itself builds, anchored on text in that page ("the region ending at
  the caption `Figure 1.`") so a layout change does not silently mis-crop.
  `docs/figures/make_figures.py` regenerates all of them (builds any missing
  example PDF; needs `pdftocairo`, `pdfcrop`, `pdflatex`).
- **Manual §5: "Will it look the same as the markdown route?"** — what is
  identical (all of the page), what differs and why (all of it in the markup:
  tables need `[c]`, `\tightlist`, number/unit spacing, citations).

---

## v1.23.0 — 2026-09-30

A heading-style toggle, font keys for LaTeX users, an update helper that
leaves a classmate's own compound library and bibliography alone, the
manual rebuilt for LaTeX users, and lualatex pinned as the engine.

### Added

- **`headings=house|latex`** (`\labsetup` key and `latexheadings` package
  option). `house` is the departmental Word look, unchanged and still the
  default; `latex` gives ordinary article-class headings (`\Large`/`\large`/
  body-size bold, arabic `1`/`1.1`, the class's own `\@startsection`
  spacing, no capitals or colon). Asked for by a peer who found the house
  headings read like hand-set `\textbf`/`\textit` rather than sectioning.
  They *are* real `\section`/`\subsection` styled with titlesec; both
  styles are now a macro (`\Lab@headings@house`/`@latex`) that re-issues the
  `\titleformat`/`\titlespacing` calls, so the key can switch at any point
  in the preamble. Under `latex`, numbering is sections and subsections only
  (`secnumbers=arabic` adds `1.1.1`): a bare `\subsubsection` straight under
  a `\section` (Glassware, Equipment...) would otherwise print `2.0.1`.
  Only headings change; the 0.5 in indent, justification and footer stay.
  Verified through both routes: `pdfmd` on the CHEM212L template and a
  pure-LaTeX build, plus smoke-test probes (option, key, and pdftotext
  checks that no house trait leaks into `latex`).
- **`mainfont`, `sansfont`, `monofont` `\labsetup` keys**, for people
  writing LaTeX directly (markdown users already had `mainfont:` etc. in
  `metadata.yaml`). They load fontspec themselves, so no `\usepackage{fontspec}`
  or `\setmainfont` is needed in the document; an uninstalled font is a
  package warning and the previous face stays, not a fatal fontspec error.
  Ignored with a warning under pdfLaTeX.
- **`update.py`** (package root): merges a new release into a classmate's own
  `chemicals.tex`/`nulab.bib` entry by entry. Entries only she has are kept;
  entries only the release has are appended; an entry both have but that
  differ keeps hers unless she has not edited it since the last sync (each
  folder records the release's entry hashes in `.nulabreport-sync.json`; for
  `pull`, git's previous commit is that record), in which case the release's
  correction replaces it. `--take id` forces the release's version. Also
  `pull` (git fast-forward, refusing over edited package files; or
  `--from DIR` for an unzipped release), `status`, and a check that
  flags a copied `nulabreport.lua` (`--fix-lua` replaces it with a symlink).
  Dry run by default, `--apply` to write, a timestamped backup in
  `nulab-backups/` before every write, and a re-parse self-check before
  anything is written. Verified against private libraries with a missing,
  a private and an edited entry, in both the `sync` and the git-`pull`
  routes, including a release correction reaching an unedited entry while an
  edited one stays put. Now also a smoke-test check.
- **`examples/latex-quickstart.tex`** (+ a `headings=latex` PDF): a whole
  report written directly in LaTeX with every common construct once and its
  markdown equivalent in the header comment.
- **Manual: a "Writing directly in LaTeX" chapter (now §5)**, the update
  helper (§2.4), "A new report folder" / "Starting from a template" / "Fonts,
  headings and other settings" (§3), and the new keys in the reference
  tables. A `pdf-engine`/fonts troubleshooting entry, plus entries for the
  new warnings.

### Changed

- **Engine pinned to lualatex** in `metadata.yaml`, `genchem-metadata.yaml`
  and `prelab-metadata.yaml` (`pdf-engine: lualatex`, was the `tex` family:
  lualatex → xelatex → pdflatex). Found with `pdffonts`: the pure-LaTeX
  templates, built under xelatex, embedded no `STIXTwoText-Bold` at all,
  because the variable STIX Two Text macOS ships has no Bold face wired up
  under xelatex, so house headings silently rendered in the regular weight.
  lualatex embeds Bold correctly. The old chain would have quietly fallen
  through to xelatex on any lualatex failure; a pinned engine reports the
  failure instead. `pdf-engine: tex` restores the fall-through.
- **Templates**: each `report-latex.tex` now carries a SETTINGS block
  (`\labsetup{mainfont, monofont, headings, ...}`) instead of a bare
  `\usepackage{fontspec}\setmainfont`, recommends `lualatex`, and CHEM101L's
  header names the right file. Each `preamble.tex` carries commented
  `headings=`/`secnumbers=` lines; `metadata.yaml` documents the font keys.
- **One version number.** `nulabreport.lua` no longer has a version header
  (it had drifted to a stale `v1.0.0` once and nothing reads it); the
  `.sty`'s `\ProvidesPackage` is the only version. Style changes bump minor
  or patch; a change to anything else that ships (lua, `update.py`, tools,
  templates, manual) bumps patch; `chemicals.tex`/`nulab.bib` edits bump
  nothing.
- `install.sh`'s closing hints now describe the real new-folder convention
  (a real `preamble.tex`; symlinks for `metadata.yaml`, `nulab.bib`,
  `nulabreport.lua`) and mention `update.py`.

### Fixed

- **The manual's typed section numbers had drifted.** Section 4 grew to 19
  subsections, so `§4.14` ("building the PDF") pointed at the raw-LaTeX
  subsection and `§4.13` ("sample blocks") at equations; a template and an
  example cited `§9` for the Tools section (it is §7 now). Every cross
  reference in the manual is now a `\ref` to a label, so it cannot drift
  again; templates and examples say "the Tools section" instead of a number.
- **Stale facts in the manual**: `footerbottom` default (0.6833 in → 0.49 in,
  since v1.6.0), the "tries lualatex, then xelatex, then pdflatex — all three
  produce identical output" claim (untrue with the house font, see above), the
  `templates/*/report.tex` filename, and "copy" (not link) for a new folder's
  metadata/bib/filter, which is the stale-copy trap CLAUDE.md §6/§7 warn about.

---

## v1.22.0 — 2026-09-28

Two real behavior changes (a new built-in plot kind, a new course default),
a pure-LaTeX template per course, and a round of fixes from an external
Cowork review of the v1.21.2 manual.

### Added

- **`titration` built-in plot kind** (`nulabreport.sty` §15, alongside
  `ir`/`gc`): `volume`/`ph` CSV columns, `apex` labelling, $y \in [0,14]$ by
  default. A real CHEM220L QCA report was hand-rolling exactly this shape as
  a raw `tikzpicture`/`axis` pair instead of a plot kind — flagged as a
  found-not-fixed item in v1.21.2, implemented here once the author
  confirmed it separately from that docs-only pass. No convenience wrapper
  (no `\titrationcurve`): `\labplot[kind=titration]{csv}{peaks}{caption}`
  is the whole point of the plot-kind mechanism, so a third built-in kind
  gets no wrapper of its own. Verified: a minimal document using
  `\labplot[kind=titration]` with no `\labdefineplotkind` call renders
  correctly (curve, axis, equivalence-point label), confirmed both by direct
  build and by the smoke test's own new assertion (below).
  - **A genuine diagnostic dead end while building this, recorded so it
    doesn't cost time again:** an early hand-written test document hung
    xelatex indefinitely (98% CPU, 5+ minutes, no output) when it called
    `\labplot[kind=titration]{...}{...}{caption text mentioning
    \labdefineplotkind by name}`. This was not a package bug — it was the
    exact same caption-self-reference mistake `docs/nulabreport-manual.tex`
    already warns about (a bare mention of a real multi-argument macro name
    inside running prose gets parsed as an actual invocation, not text) —
    reproduced here for a `\newcommand`-based macro (not `\NewDocumentCommand`
    like the earlier `\labdefineplotkind`-in-a-`\labplot`-caption instance
    found in v1.21.2's own `examples/plot-kind-demo.tex`), and apparently
    without the "extra }" error the xparse-based case gave — instead a
    long, CPU-bound stall. Isolated by bisection: the identical kind
    definition and `\labplot` call, with only the caption text changed,
    compiled in the same few seconds every other file in this pass did.
    Nothing in `nulabreport.sty` was at fault; confirmed by testing the
    exact same addition defined in a user preamble (not inside the .sty)
    both under a fresh kind name and by literally redefining `titration`
    itself — both compiled fine, isolating the cause to the caption text,
    not the kind's placement or name.
- **genchem now defaults `tableskip`/`captionskip` to 1pt** (was the
  package-wide `0.3\baselineskip` for every course). Both real CHEM101L
  reports on file set `\labsetup{tableskip=1pt, captionskip=1pt}`
  identically themselves — flagged as an observation, not promoted, in
  v1.21.2's docs-only pass; promoted here once the author confirmed it
  separately. Implementation follows the same deferred-boolean pattern
  already used for genchem's default colour scheme
  (`\Lab@genchemscheme`/`\LabScheme{word}`, v1.10.0): `\LabTableSkip`/
  `\LabCaptionSkip` aren't `\newlength`'d until long after
  `\ProcessOptions` runs, so `\DeclareOption{genchem}` only records
  `\Lab@genchemtableskiptrue`, applied once those registers exist. A
  report's own `\labsetup{tableskip=...}`/`\labsetup{captionskip=...}`
  afterwards still wins. Verified directly: `\typeout{\the\LabTableSkip}`
  after `\usepackage[genchem]{nulabreport}` prints `1.0pt`; the same probe
  after `\usepackage[orgchem]{nulabreport}` still prints `4.35pt`
  (`0.3\baselineskip` at 12pt), confirming other courses are unaffected.
  Now also a dedicated smoke-test check (below), since no fixture in that
  suite exercised genchem at all before this.
- **A pure-LaTeX template alongside each markdown one**, for anyone writing
  directly against `nulabreport.sty` in a plain LaTeX editor (VS Code,
  Overleaf, ...) rather than markdown+`pdfmd` — `templates/*/report-latex.tex`
  (CHEM101L, CHEM212L, CHEM220L), same headings, same course convention,
  same placeholder prose as the markdown sibling. Front-matter fields
  (`\LabExperiment`, `\LabCourse`, `\LabInstructor`, `\LabUnknown`, ...)
  that `pdfmd` would normally translate from YAML are set directly with
  `\renewcommand`, confirmed byte-for-byte identical to the `pdfmd`-built
  render on CHEM220L (the one with the most front-matter fields: `unknown:`,
  `course:`, `section:`, `instructor:`, `performed:`, all present). One real
  gap surfaced and documented rather than papered over: nulabreport's house
  citation style (superscript-bracket APA-7) is a pandoc-citeproc +
  `nu-labreport.csl` construct with no plain-LaTeX equivalent — each
  `report-latex.tex` uses an ordinary `thebibliography` instead, with a
  comment saying so and pointing at natbib/biblatex for anyone who needs
  more.
- **`dependencies/smoke-test.sh`: a genchem-default probe and an updated
  plot-kind check.** A tiny `\typeout`-based probe document (not a full
  fixture — this is a package-internal length register, invisible to
  `pdftotext`) asserts `\LabTableSkip`/`\LabCaptionSkip` are exactly `1.0pt`
  under `\usepackage[genchem]{nulabreport}`. The existing "custom plot kind"
  check in the `LR_sample_plots.md` fixture now exercises the *built-in*
  `titration` kind directly (its own `plots-preamble.tex` no longer needs a
  `\labdefineplotkind` call at all) — renamed accordingly; the mechanism for
  defining a genuinely new kind is still covered by `examples/plot-kind-demo.tex`
  (see below), just no longer inside the smoke test itself.

### Changed

- **`examples/plot-kind-demo.tex` now demonstrates two different things,
  deliberately**: the built-in `titration` kind used directly (no
  `\labdefineplotkind`), and a genuinely new kind, renamed from `titration`
  to `uvvis` (a synthetic single-band absorbance spectrum,
  `examples/uvvis_demo.csv`) now that `titration` is shipped and would only
  be a confusing, redundant redefinition. `uvvis` also reconciles this file
  with `docs/nulabreport-manual.tex`'s own pre-existing `\labdefineplotkind`
  stub example, which already used that name.
- **The manual's front matter/dependency framing is now explicit that the
  markdown workflow needs `pdfmd` specifically, not just pandoc** —
  raised directly by the author: `experiment:`/`group:`/`course:`/
  `section:`/`instructor:`/`performed:`/`unknown:` are not pandoc
  variables, and nothing but `pdfmd` translates them into the
  `\renewcommand`s the title block reads (this was already true and
  already documented in CLAUDE.md §5, but the manual itself, read by a
  general reader rather than an AI session, only said "pandoc 3" as a
  dependency). New note in §1 states both real workflows (markdown+`pdfmd`
  vs. the new pure-LaTeX templates) and what each one actually needs;
  §2.3 "Giving it to a classmate" updated the same way.

### Fixed

Found by an external Cowork review of the v1.21.2 manual (2026-09-28),
none of it caught by the build log (no undefined references, no citation
errors) — all four required actually rendering the page:

- **A real rendering bug on the `\procstep` keys table (§4.11)**: the
  `blank` row's unbroken `noobs`/`photo`/`mass`/`yield` cross-reference
  chain overflowed roughly 2.6in past the column and off the page edge —
  the table used auto-sized `tabular{@{}ll@{}}` columns, which don't wrap;
  every other reference table in the manual already uses fixed-width
  `p{}` columns for exactly this reason. Fixed by giving this one the same
  treatment (`p{0.22\textwidth}p{0.68\textwidth}`) and breaking the
  cross-reference chain onto commas instead of a slash-run.
- **A personal absolute path baked into copy-paste Tools examples**
  (`python3 ~/dev/python-projects/pdfmd.py ...`, contradicting §4.14's own
  `pdfmd report.md`, and §2.3's "hand the folder to a classmate" framing).
  Fixed to plain `pdfmd`, matching §4.14 throughout.
- **`docs/LOCAL-NOTES.md`'s "delete before sharing" instruction wasn't
  reflected in the manual's own "Giving it to a classmate" section.** Added
  a note there listing `CLAUDE.md`, `tools/CLAUDE.md` and
  `docs/LOCAL-NOTES.md` explicitly, plus a note that a zip of a working
  copy (rather than a fresh clone) also carries whatever `_superseded/`/
  `backups/` hold locally.
- **§4.6 explained `\irspectrum`'s placement argument only later, by
  analogy, under `\irspectrumstack`** — minor, not blocking, per the
  review. Added a paragraph introducing it where `\irspectrum` itself is
  first introduced.

### Found, not fixed (flagged for separate confirmation)

- **A real UV-Vis need exists in CHEM341L, and it doesn't fit the existing
  plot-kind mechanism.** `CHEM341L/report/Lab2` (OneDrive, read-only per the
  author's explicit instruction — cloud-storage reports are not to be
  modified) has real `parse_vqud.py` output: a concentration-vs-absorbance
  Beer's-law standard/calibration curve with per-group replicates, not a
  wavelength-scan spectrum. The plot-kind mechanism (`\labplot`/
  `\labdefineplotkind`) is built for a CSV trace with trough/apex peak
  labels; a fitted regression line with its own equation and $R^2$ is a
  genuinely different shape it doesn't cover. Noted in the manual's Known
  Limitations; not implemented. CHEM341L's Lab2 report itself is still a
  Word `.docx`/`.pdf`, not built with nulabreport at all — no CHEM341L
  template exists yet for the same reason as before.
- The LR1-2 stale-fork finding from v1.21.2 remains genuinely unaddressed,
  by the author's explicit instruction this round: cloud-storage reports
  are off limits; only files under `~/Downloads` may be touched. Not a
  change of plan, a confirmation of the existing flag.

---

## v1.21.2 — 2026-09-28

Documentation and examples only. Nothing about how a report is written or
rendered changes; every fact below was checked against the real files, not
assumed.

### Changed

- **The manual (`docs/nulabreport-manual.tex`) is rebuilt to publication
  quality**, driven by a full read of this changelog (v1.0.0 → v1.21.1) and a
  scan of every real report on disk across CHEM101L, CHEM211L, CHEM212L and
  CHEM220L (CHEM341L has no report on disk yet). Its own "Changelog" section
  is removed — this file is now the only copy, as the header above says.
  Added: a **Component versions** table (this package's `.sty`/`.lua`, the
  data files that don't carry an independent version, vendored chemfig
  1.71, the bundled STIX Two family, `pdfmd.py` named but tracked in its own
  repo) with a short "how to update this after a knowledge cutoff" note —
  read `\ProvidesPackage` for the real current version, then read every
  entry in this file newer than the table says. A full **Tools** section,
  one subsection per `tools/*.py` script, with usage and the real end-to-end
  workflows (own `.SPA` → CSV → `\irspectrum`; WebBook `.jdx` → CSV; Thermo
  `.RAW` → CSV → `\chromatogram`/integration tables). Full coverage, for the
  first time, of `\procstep`/`\proclist`/`\procheader`/`\proccleanup`,
  `\prelabphysical`/`\prelabhazards`, `\irspectrumpage`/`\labstackpage`/
  `\chromatogrampage`, `\LabScanFigure`, and a complete `\labdefineplotkind`
  custom-kind walkthrough. Both real raw-LaTeX authoring conventions found in
  use are now documented side by side: the `` ```{=latex} `` fence (already
  covered) and CHEM212L LR1-2's `\input{tex/fragment.tex}` style (real,
  16 call sites, previously undocumented). An expanded course/option matrix
  and troubleshooting section, cross-referencing the recurring failure modes
  this file already catalogues. A handful of curated excerpts (5-15 lines
  each) from real reports illustrate each course's conventions, credited
  generically ("a CHEM212L orgchem report") with no student names, grades or
  literal file paths — chosen over copying full reports in or staying purely
  synthetic, per the author's explicit call.
- **`examples/` rebuilt to exercise every feature family**, not just IR: one
  self-contained `.tex` demo each for chemicals/materials tables, prelab
  (`\procstep` full key sweep, `\prelabphysical`/`\prelabhazards`),
  chromatograms (single/stack/page/cropping), a custom `\labdefineplotkind`
  walkthrough, stack pages, tables-and-schemes (booktabs vs. grid, a chemfig
  scheme shown both authoring-convention ways, `sidefigure`/`sidetable` with
  `width=auto`), and a peer-share landscape handout. All use small synthetic
  or minimal fixture data, never fabricated instrument binaries (the macros
  only ever read CSV). `examples/tools-walkthrough/` demonstrates
  `jdx_tool.py` end to end on a small honest synthetic JCAMP-DX fixture; the
  binary formats (`spa_tool.py`'s `.SPA`, `gc_tool.py`'s `.RAW`) are
  documented by exact command rather than fabricated. New
  `examples/README.md` indexes all of it. `ir-spectrum-demo.tex` and its two
  CSVs are unchanged.
- **`nulabreport.lua`'s own version now tracks `nulabreport.sty`'s**, bumped
  to v1.21.2 here from a stale "v1.0.0 (2026-09-02)" header that had sat
  through a year of real functional changes (booktabs tables, `table_grid`,
  the number/unit no-break-space pass, ...). Bump it, to the same string, in
  the same commit as any future `.sty` version bump — it has no `\listfiles`
  equivalent of its own to catch drift, so this is the only discipline that
  keeps it honest.
- `CLAUDE.md`: added `genchem-metadata.yaml`/`prelab-metadata.yaml` to the
  file table (real, in use — CHEM101L lab4's `metadata.yaml` symlinks to the
  former — but missing from the table); §6 open threads updated to mark this
  item done and record two findings from the report-folder scan that are
  explicitly *not* fixed in this pass (see below).
- `dependencies/README.md`: the bundled-scripts table listed only two of the
  now ten scripts in `tools/`; lists all ten.
- **`dependencies/smoke-test.sh` extended to cover everything added since
  v1.5** (added mid-pass, at the author's explicit request). New "v1.5+
  features" section: three small fixture documents
  (`LR_sample_plots.md`/`_prelab.md`/`_peer.md`, each with its own minimal
  preamble), one lualatex build each — not multiplied across every
  engine/layout/scheme the way the existing matrix is, since these check
  that a feature builds and measures right, not cross-engine agreement,
  which the existing matrix already covers. `LR_sample_plots.md`: a
  sidefigure/chemfig, `\irspectrum`/`\irspectrumcompare`/`\irspectrumstack`/
  `\irspectrumpage`, `\chromatogram`/`\chromatogramstack`, and a genuinely
  new plot kind declared with `\labdefineplotkind` (a titration curve) and
  used through `\labplot`. `LR_sample_prelab.md`: `prelab` mode, every
  `\procstep` key, `\prelabphysical`/`\prelabhazards`. `LR_sample_peer.md`:
  `furniture=false`/`captions=bare`. 16 new measured assertions (figure
  count/order, specific field text present, page counts, landscape/`/Rotate`
  geometry, footer absence) — not just "did it build."
  Three real bugs found and fixed building these fixtures, all before any
  of them reached the smoke test itself:
  - **`sed -i SCRIPT file` (no backup-suffix argument) is a GNU-ism** — BSD/
    macOS sed instead treats `-i`'s very next argument as the mandatory
    backup suffix, silently swallows the `s/...127/` script as that suffix,
    and tries to run the *filename* as a sed script instead
    (`sed: 1: "metadata.yaml": invalid command code m`, visible as the very
    first line of every run on the author's own Mac, always ignored until
    now). Present since this line was written; never caught because the
    substitution it exists to perform (fall back off STIX Two Text) never
    mattered on the author's own machine, which already has real STIX
    installed. Fixed to the portable `-i.bak` + `rm` form, identical result
    on GNU and BSD sed.
  - **`\prelabphysical`/`\prelabhazards` written bare in markdown (no
    `` ```{=latex} `` fence) hit the exact raw-LaTeX truncation trap
    `docs/nulabreport-manual.tex`'s new "Raw LaTeX in markdown" section
    documents** (`! Paragraph ended before \prelabphysical code was
    complete.`) — a mistake in the new fixture, not a package bug, but a
    live confirmation that the trap is real for these two macros too, not
    only `\irspectrum`/`\chromatogram`.
  - **The peer-share height/margin trap `docs/nulabreport-manual.tex` §4.9
    already documents is real and was reproduced building
    `LR_sample_peer.md`**: reusing the smoke test's shared `metadata.yaml`
    (1in/1.17in margins, ~6.27in landscape textheight under this geometry)
    with `height=6.8in` (calibrated in the manual's own example for a real
    peer-share document's `margin=0.6in`, ~7.3in textheight) silently
    produced an extra page, `Overfull \vbox`-style, exactly as documented.
    Fixed in the fixture with `\geometry{margin=0.6in}` in its own preamble,
    matching what a real peer-share document's own `metadata.yaml` sets —
    not a package fix, a confirmation that an already-documented pitfall is
    exactly as sharp as described.
  Also found and fixed in the manual/examples themselves while building
  them (not the smoke test): `\procstep`'s `blank` key was documented as
  taking free-text label content (`blank={...}`) when it's actually a plain
  boolean like `noobs`/`photo`/`mass`/`yield` (fixed
  `docs/nulabreport-manual.tex` and `examples/prelab-demo.tex`); and any
  backslash LaTeX macro in a double-quoted YAML front-matter value silently
  loses a letter with no error — `date: "\today"` prints "oday",
  `author: "A. Student \role{...}"` prints "A. Student ole{...}" (both
  found live, the second in the manual's own §3 front-matter example) —
  because a double-quoted YAML scalar processes C-style backslash escapes
  (`\t` = tab, `\r` = carriage return, ...), a real risk for any macro
  starting `t`/`r`/`n`/`b`/`f`/`v`/`a`. Single-quote any YAML value
  containing a LaTeX command instead (`'\today'`, `'\role{...}'`) — no
  escape processing at all. Both are now in the manual's troubleshooting
  section, generalized to the whole class, not just the two instances
  found. Also fixed: the manual's own curated CHEM212L excerpt and the new
  `templates/` (below) copied a labelling idiom that only applies to a
  pandoc-rendered table (`` `\label{tbl:id}`{=latex} `` inline in ordinary
  prose) into a `\chemicals{}{caption}` call already sitting inside a full
  `{=latex}` fence, where the backticks and `{=latex}` suffix are just
  literal characters — printed as literal `"=latex` text in the caption.
  Fixed to the correct form for this context, already documented
  elsewhere in the manual: `\label{...}` written bare, no backticks.
- **New `templates/` directory**: a minimal skeleton `report.md` +
  `preamble.tex` per course with a real report on file (CHEM101L genchem,
  CHEM212L orgchem+titlepage, CHEM220L qca+titlepage) — standard section
  order, each course's own observed real convention
  (`\labsetup{tableskip=1pt,captionskip=1pt}` for genchem,
  `chembleed=0.35in` for orgchem, `unknown:` for qca), bracketed
  `_[Placeholder: ...]_` prose instead of empty headings. Built and visually
  checked with `pdfmd` like every other change in this pass, which is what
  caught the two front-matter/labelling bugs above — both were introduced
  writing these templates, not latent bugs in the package.

### Found, not fixed (flagged for separate confirmation)

- **CHEM212L `LR1-2/tex/chemicals.tex` and `tex/nulab.bib` are live, currently
  forked copies** of this package's shared master — missing roughly 230 and
  1000 lines respectively of compounds/bib entries added since the fork,
  reachable because `LR1-2/preamble.tex` still reads `\input{tex/chemicals}`
  and its `metadata.yaml` sets `bibliography: tex/nulab.bib`. This is the
  exact trap CLAUDE.md §4 already documents as having broken two reports
  (LR1-2 in v1.8.1, LR3 in v1.9.1) — LR3's own copies are clean; LR1-2's
  regressed back to forked since. Outside this package repo, so not touched
  here; needs the author's own confirmation before anyone overwrites it.
- **CHEM220L LR2 hand-rolls a raw `tikzpicture`/`axis` pair for a titration
  curve** — exactly the shape `\labdefineplotkind` (v1.19.0) exists to
  abstract. Real feature idea (a titration/calibration plot kind), not a
  docs gap; noted in the manual's Known Limitations, not implemented.

---

## v1.21.1 — 2026-09-28

Plots draw their trough tips where the data puts them.

### Fixed

- **Every `\labplot`-family trace (`\irspectrum`, stacks and compares,
  `\chromatogram`) now uses `line join=round`.** TikZ's default miter join
  drew each sharp trough tip as a spike past the data point, up to the
  miter limit (10 × half the line width). On a 600 dpi render of a
  digitized SDBS spectrum, the red line ran up to 17 px (about 1 %T) below
  the true minimum at sharp tips; with round joins the worst pixel is
  3.2 px from the curve, which is the half-width of the 0.5 pt line, and
  every CSV point lies on the line. Troughs used to read slightly too deep;
  nothing else moves.
  - *How it was measured:* the red trace was read back off the render and
    compared with the CSV polyline by distance transform, in both
    directions. Figures with sharp bands change by at most about 1 %T at
    their tips.
  - *Why a package fix:* a report can't set this itself. A key with a `/`
    in it, passed to `\irspectrum` (for example `every axis plot
    post/.append style`), doesn't reach the plot through `\labplot`'s key
    parsing.

### Added

- **`nulab.bib`: generic `nist-webbook`, `chemicalbook` and `fisher-sds`
  keys** for pre-lab checklists. They work like `pubchem`: cite the bare
  key once, with a `<!-- -->` block beside it naming each spectrum or SDS.
- **Per-spectrum entries for LR6:** `nist-webbook-lr6` (combined),
  `nist-webbook-methyl-cinnamate`, `nist-webbook-methanol`,
  `chemicalbook-ir-trans-cinnamic-acid-kbr` and `-nujol`. Every url was
  re-fetched and is byte-identical to the local file the figure was made
  from, and the entry comments say which WebBook index or SDBS image each
  one is.

---

## v1.21.0 — 2026-09-28

For the LR6 prelab (methyl *trans*-cinnamate). Nothing in `nulabreport.sty`
changes; two compounds and a tool are added.

### Added

- **`chemicals.tex`: `trans-cinnamic-acid` and `methyl-trans-cinnamate`**,
  each from three sources (several-sources convention, as `khp`):
  PubChem (CIDs 444539 and 637520), crc97 and a Fisher SDS, with new
  `pubchem-*` and `sds-*` entries in `nulab.bib`. The SDS urls were
  re-fetched and are byte-identical to the local copies.
  - Density: neither PubChem record has one, so it comes from crc97,
    read off the rendered pages (No. 2399, 1.2475 at 4 °C; No. 7133,
    1.042 at 36 °C, the melt). The SDSs agree (1.248; 1.042 at 36 °C).
  - Flash points: from the SDSs, since PubChem has none (100 °C;
    > 110 °C).
  - Methyl cinnamate's mp: its record has no Melting Point section, so
    36 comes from the Physical Description (Merck; Sigma-Aldrich 36–38;
    crc97 36.5; SDS 33.5–36).
  - Hazards: both the PubChem GHS and the SDS OSHA classifications are
    given, as for `khp`.

  Each entry's comment says field by field where each value came from.
- **`tools/ir_digitize.py`: an IR spectrum published only as an image →
  the house CSV pair**, through `jdx_tool.py`'s own writers. It was needed
  because *trans*-cinnamic acid has no WebBook IR; ChemicalBook serves
  SDBS plot images. The `sdbs` layout finds the plot box and both axes
  from the image, including SDBS's change of scale at 2000 cm⁻¹, and
  checks them; `manual` takes pixel calibration points for any other %T
  plot. It keeps both ends of each pixel column's trace, so tips are not
  averaged away. Each run redraws the curve over the trace and fails
  below 0.98 recall or precision. Optionally it checks typed-in reference
  peaks. Validated on both SDBS No. 1997 images (KBr disc JPEG, Nujol mull
  GIF): redraw 1.0000/1.0000; 32 of 35 listed peaks matched on each, with
  median position errors of 1.3 and 1.2 cm⁻¹. The rest are close pairs or
  shoulders below the image's resolution (7.6 cm⁻¹/px above 2000, 3.8
  below). SDBS's printed %T turned out to sit about 4 % below its own
  plotted scale (plot = 1.035–1.046 × table + 0.1–0.9); details are in
  the script's docstring. The CSV plots with `\irspectrum` and reads in
  `spa_peaks.py` and `ir_corr.py`.

### Changed

- `tools/CLAUDE.md`: scipy is now installed for the system `python3` (at
  the author's request), so the venv workaround there is only needed on
  other machines.

---

## v1.20.1 — 2026-09-28

No change to how anything renders or how a report is written.

### Fixed

- **TikZ `positioning` library is now loaded.** Relative placement such
  as `\node (n2) [below=of n1]`, used for the prelab flowcharts, stopped
  the build with `Package PGF Math Error: Unknown function 'of'`: only
  `pgfplots.groupplots` (and chemfig's `arrows.meta`) were loaded, so TikZ
  read `of n1` as a maths expression. Found building LR6 `prelab6.md`,
  which had worked around it with its own `\usetikzlibrary{positioning}`
  (since removed from that document).

---

## v1.20.0 — 2026-09-26

From the author's LR4-5 review. One new macro family, four fixes that change
how existing reports render, and a tool.

### Added

- **`\irspectrumpage[keys][where]{panels}{caption}`**, with the generic
  `\labstackpage[kind=...]` and `\chromatogrampage`. The same `\irpanel`
  list as `\irspectrumstack`, given a page of its own with the caption at
  its foot. The call puts nothing into the text: the page it falls on fills
  and breaks exactly as it would without it, and the spectrum page is
  shipped straight after that page (`next`, the default) or straight before
  it (`previous`, alias `before`). A paragraph or a table running across the
  point simply carries on on the page after. Panel height is measured, not
  guessed: the caption is typeset and measured first (under a stand-in for
  the plot, so the interline glue between them counts), the stack is
  rendered at a trial height, and the height is corrected until the page is
  full to within 0.5 pt (2 pt kept free). Measured on LR4-5: last ink at
  10.41 in on the stack pages against 10.39 to 10.43 in on text pages.
  1 panel warns; 2 to 4 share one page; more than 4 split over ceil(N/3)
  pages of 2 or 3, one figure number, the caption on the last page and
  "Figure N, continued on the next page." on the others.
  Mechanism: pages are typeset into saved boxes at the call site (so
  `\label`/`\refstepcounter` are ordinary); the call leaves a zero-size
  insertion (class `\Lab@pg@ins`, `\count` 0) as its anchor; the kernel's
  `build/page/before`/`after` hooks count the anchors on each page as it is
  output and ship the saved pages through `\@outputpage` itself, so they
  get the page counter and the eso-pic furniture. `\@reinserts` puts the
  anchor back after a special output, as the kernel does for footnotes. Not
  a `[p]` float: that queues behind any waiting figure and cannot go before.
  Verified on a 13-page test (table spanning pages, `previous` split 3+2,
  single panel, float stack) and on LR4-5 (five stack pages).
- **`tools/ir_corr.py`**: Pearson r between plain IR CSVs on a common 1 cm-1
  grid, 700 to 3900 cm-1, the method LR4-5 now states in its text.
  Reproduces LR4-5's published values exactly. numpy only.
- **`nulab kind <k> stack` style**, applied to every panel of a stack, empty
  unless a kind sets it (`\labdefineplotkind` defines it empty).

### Changed

- **Footer separator: `\\` for every course but genchem** (the QCA form:
  department on one line, course on the next, no `|`). The author asked for
  it after LR4-5's footer wrapped straight after the `|`; that wrap turned
  out to come from the report having been built in DejaVu Serif (below),
  not from the package. genchem keeps the Word form's `|`.
- **Full-width tables get a full-width caption.** `labtabularbt` with
  placement `l` (explicit column widths summing to `\LabTblW`, i.e. the
  table already spans the line) now sets `\LTcapwidth` to `\linewidth`;
  the `tablecapwidth` fraction (0.5) still applies to natural-width `c`
  tables, where it was introduced. Long band-table captions had been
  squeezed into a narrow centred block of four or five lines.
- **IR stacks: every y label at the same distance from the axis.** It used
  to sit outside each panel's own widest tick label, so a "100" panel's
  label stood further left than an "80" one. Fixed offset = outside tick
  length + the tick label's inner seps + width("100"); applied through the
  new `nulab kind ir stack` style, so singles and GC stacks are unchanged.
  (The shift is `yshift`: the label is already rotated; an `xshift` slid it
  along the axis onto the tick labels, caught on the first render.)
- **`\Rf` ends in `\xspace`.** "`\Rf 0.092`" printed "Rf0.092": TeX's
  tokenizer drops the space after a control word. Punctuation still follows
  tight; in maths the added space is ignored.
- **nulabreport.lua: a number and its unit never split across a line.** A
  space or source line break between a Str ending in a digit and a unit Str
  (cm, mL, g, mg, mmol, M, %T, ppm, Hz, °C, ...; list in the filter) becomes
  a no-break space (`~`). Runs before the Table pass, so cells get it too.

### Found, not changed

- pdfmd silently rebuilt LR4-5 in DejaVu Serif because STIX Two Text has no
  "≈" (U+2248), typed in four NMR table cells. Fixed in the report (`$\approx$`,
  CLAUDE.md sec. 8's rule); a package-level `newunicodechar` fallback for
  such glyphs would stop it recurring.
- A `(crc97)` citation key inside a `chemicals.tex` field (petroleum ether's
  flash point) prints literally; citations there are never processed.

---

## v1.19.0 — 2026-09-26

Adds gas chromatograms and makes the spectrum-plotting machinery generic.
Nothing already written changes: every IR figure renders pixel-identically.

### Added

- **`tools/gc_tool.py`: Thermo Xcalibur `.RAW` (GC) files, read directly.**
  numpy only; no Xcalibur, Thermo DLLs or .NET needed. The format is
  undocumented and was reverse-engineered on CHEM211L LR4's five runs (TRACE
  GC Ultra, FID, file version 63), then checked against the lab's own
  Xcalibur CSV exports of the same files. All five match point for point,
  and `convert` writes an archival CSV byte-identical to Xcalibur's export
  apart from the source-path line. Layout, validation and the integration
  method are in the script's docstring. Subcommands: `info` (acquisition
  date, instrument, and the embedded instrument method: oven program,
  inlet, carrier, FID), `convert`, `crop`, `integrate`, `verify`, `batch`.
- **Integration: triangulation *and* trapezoidal, from the same peak
  windows.** `integrate` prints both as markdown tables (LR4's Tables 4 and
  5), with area % over the analytes only (`--solvent` is labelled but
  excluded) and, with `--known`, known % and % error. The baseline is
  `auto` (SNIP), `flat` (LR4's original method), piecewise anchors, or
  `none`. Against LR4 group 1 with anchors, triangulation % is 2.69 /
  5.54 / 16.57 / 25.65 / 49.55, where LR4 had 2.69 / 5.46 / 16.99 /
  26.05 / 48.81; the full comparison is in the docstring, section 4.
- **`\chromatogram[opts][placement]{csv}{peaks}{caption}`**, plus
  `\chromatogramstack`/`\chrompanel`. Peak list `tR/apex_y/label_y/{name}`:
  horizontal name-over-tR labels above the apex, with a leader line.
  `technique=gc` is the default, and `technique=` picks another plot kind
  once one is defined (no `hplc` is defined yet, deliberately).
- **Cropping.** Either crop the axis (`xmin/xmax/ymax`) or crop the data
  with `gc_tool.py crop`: trim, baseline-correct, and blank excluded ranges
  as nan, drawn as gaps via `unbounded coords=jump`.
- **Plot kinds: `\labplot`, `\labstack`/`\labpanel`, `\labdefineplotkind`.**
  An IR-only mechanism is now kind-generic, as the author asked ("can we
  make that kind of feature universal? not only ir specific"). A kind holds
  the CSV columns, the axis defaults, and `trough` or `apex` labels. The
  built-in kinds are `ir` (the exact keys `\irspectrum`/`\irspectrumstack`
  hardcoded, moved unchanged) and `gc`. `kind=`/`technique=` are split off
  the option list with l3keys `\keys_set_known:nnN`, and the rest passes to
  pgfplots verbatim. An unknown kind raises an error that names
  `\labdefineplotkind`.

### Changed

- `\irspectrum`, `\irspectrumstack` and `\irspectrumcompare` are thin
  wrappers over `\labplot`/`\labstack`. `\irpanel` is `\labpanel`.
  **Verified pixel-identical** at 150 dpi: an IR test document (float,
  `[none]`, compare, a three-panel stack, a landscape page) was built with
  pdfmd against v1.18.1 and against v1.19.0, and all five pages matched.
  The v1.18.1 build was forced through `TEXINPUTS`, and that it really
  loaded the old file was confirmed by recolouring its trace and seeing the
  change in the render.

### Found while building (all fixed; details are in the comments)

- A chromatogram label's text was cut at the frame near `xmin`: the gc kind
  now uses `clip mode=individual`.
- A `ymax` below a saturated peak made TeX overflow ("! Dimension too
  large") on *every* label, not just that peak's. The fix is two parts:
  `gc_tool.py` clamps that peak's `apex_y` to `ymax` and adds
  `restrict y to domain*=-ymax:ymax`. The curve alone didn't overflow; the
  labels did.
- `batch` writes bare `\chromatogram` calls inside `\begin{landscape}`, the
  same as `spa_tool.py batch`. pandoc passes that whole block through as
  raw LaTeX, so a `{=latex}` fence inside it printed literally. (A
  multi-argument call in report prose still needs the fence, per CLAUDE.md
  §4.)
- Pipe tables longer than 72 characters get column widths from their
  separator dashes, so `integrate` writes aligned tables whose dashes match
  each column's width; equal dashes had wrapped "1-Propanol".

---

## v1.18.1 — 2026-09-26

No change to how anything renders or how a report is written. The folder is
now a private git repository.

### Changed

- **`prelab-metadata.yaml`: `bibliography: nulab.bib` instead of an
  absolute `/Users/...` path.** This needs pdfmd ≥ 3.11.0, which adds a
  symlinked metadata file's real directory to Pandoc's resource path, so
  the file still finds `nulab.bib` from every prelab folder it's symlinked
  into. Verified on the LR4-5 prelabs (`prelab4`, `prelab5`, `prelab5.5`):
  pixel-identical to the absolute-path build, with the references intact.
- **Comments and docs:** the author's first name became "the author", and
  pronouns became they/their. Mentions of graded work used as measurement
  sources now say "reference reports". The specific graded file named in
  `nulabreport.sty`'s IR notes was dropped. Author credits (the header of
  `nulabreport.sty`, `CLAUDE.md`) are unchanged. The sample report's
  `author:` is now "Student Name".
- **Process:** `CLAUDE.md` now says "commit first" instead of backing up
  into `_superseded/`. `_superseded/`, `backups/`, build output and
  `__pycache__/` are git-ignored. The last pre-git snapshot is
  `_superseded/nulabreport.pre-publish.20260926-162236.tar.gz`.

---

## v1.18.0 — 2026-09-24

### Added

- **Per-report concentration/form in `\chemicals`** (§10): a key may carry a
  bracketed value, `\chemicals{sodium-hydroxide[0.11487~M], khp[solid],
  phenolphthalein[indicator solution]}{caption}`, printed as a second line
  of the Compound cell (no new column). Asked for after LR1's grader
  feedback ("indicate molarities for solutions") on the Chemicals table: the
  same library entry is a solid in one report and a ~0.1 M solution in
  another, so the concentration belongs to the call, not to `chemicals.tex`.
  - Mechanism: a new `form` key for `\chemical`'s existing override argument
    (`\chemical[form={...}]{id}`). It is not a library field (not in
    `\Lab@ch@eachfield`, never stored by `\DeclareChemical`). The key bakes
    the `\newline` into its own value, so the name cell is just
    `\Lab@ch@name\Lab@ch@form` with no `\if`. That keeps the row macros
    unconditional, per the v1.13.0 longtable rule.
  - Parsing happens in one shared expl3 helper, `\__nulab_chem_collect:NNn`,
    now used by `\chemicals`, `\prelabphysical` and `\prelabhazards`. Each
    item is read with a delimited parameter against a `[\q_nil]` sentinel.
    A bare key emits `\row{key}`, exactly as v1.17.0 did. A `key[value]`
    emits `\row[form={value}]{key}`. The existence check and warning still
    run here, outside the table. The value ends at the first top-level `]`
    and the list is comma-split, so a value containing `,` or `]` must be
    braced (same rule as `source=`). The two per-table token lists
    `\l__nulab_prelabphys_tl`/`\l__nulab_prelabhaz_tl` were removed in
    favour of the shared `\l__nulab_chemrows_tl`.
  - `\qty{..}{\molar}` renders "mol dm⁻³" with digit grouping here and
    overran the 0.150 Compound column in LR2. Write `0.11487~M` in the value.
- **Short markdown tables are kept whole** (`nulabreport.lua`,
  `table_booktabs`): for up to `KEEP_WHOLE_ROWS` (10) body rows, every body
  row but the last ends `\\*`, so longtable moves the table to the next page
  as one piece. Found on LR2, where a 4-row data table split 3 / 1 with its
  last row alone under a repeated header. The trade-off is white space at
  the foot of the previous page (LR2 p. 7). The grid path is unchanged.

### Fixed

- `chemicals.tex`, `khp`: `mp = 295--\allowbreak 300`. The unbroken range
  was wider than the 0.066 m.p. column and ran into the b.p. cell.

---

## v1.17.0 — 2026-09-23

### Added

- **`\irspectrumstack[opts][placement]{panels}{caption}`** (§15): N >= 2
  stacked IR panels, one `\irpanel{csv}{panel options}{peaks}` per panel,
  top to bottom. Same per-panel meaning as `\irspectrumcompare`, same
  `[t]`/`[none]` placement convention. Written for LR4-5, whose two pairs of
  two-panel figures each repeated the product spectrum (aldehyde / product
  / stock alcohol; benzhydrol / product / NIST benzophenone).
  `\irspectrumcompare` is now a thin wrapper
  (`\irspectrumstack[height=6.2cm,#1][#2]{\irpanel..\irpanel..}{#9}`);
  LR3 (28 pp.) and prelab5 (4 pp.) rebuilt pixel-identical at 60 dpi except
  prelab5 p. 3's scheme arrow (the arrow change below).
- **Default panel height** for a stack with no `height` of its own:
  `(min(\topfraction, 1 - \textfraction) x \textheight - 2.0cm) / N`.
  The `\textfraction` term is the finding of this release: a `[t]` float
  can only go in the top area of a page that still leaves `\textfraction`
  (0.2) for text, so no float taller than 0.8 `\textheight` is ever placed,
  however high `\topfraction` goes, and with no `p` fallback (v1.14.5) it
  and every later `[t]` float are flushed at `\end{document}`. A first
  version using `\topfraction` alone did exactly that to LR4-5 (0.95 in its
  preamble): the 3-panel stack measured 20.1cm against the 0.8 x 22.43 =
  17.9cm cap, and Figures 3–6 all landed after the appendix. This is very
  likely also the unexplained ~8.7cm/panel ceiling recorded in LR3's
  `preamble.tex` (2 x 8.7cm + labels + caption + `\textfloatsep` ≈ 17.9cm);
  not re-tested on LR3. The 2.0cm overhead is 0.82cm measured (3-panel
  stack, four-line caption, LR4-5 p. 25 at 300 dpi) + `\textfloatsep` +
  ~0.5cm for a longer caption.
- **`sidefigure`/`sidetable` width `auto`**: wrapfig's own `0pt` mode, the
  wrap sized to the content's natural width (one hbox: a graphic, chemfig
  or tabular), caption set to the same width. No width to guess for a
  chemfig structure.
- **Scheme arrows sized to their labels.** A horizontal chemfig `\arrow`
  with no explicit length is lengthened so its visible shaft is
  `\LabArrowLabelPad` (0.5em) longer than its wider label at each end, never
  shorter than chemfig's default (`arrow coeff` 1 x `compound sep` 5em,
  minus 1em `arrow offset` each end: ~27pt under `\footnotesize`, against a
  ~45pt "CH3OH, 0 °C" label in LR4-5's first compile, which ran onto both
  molecules). Per-call factors (`[,2.6]`, `[,3.2]`) fixed that but were
  guesses, too long, and pushed Reaction 2 11.6pt past the text width with
  its number on a line of its own. Implemented by wrapping chemfig's
  internal `\CF_arrowf` (same in the vendored v1.71 and TeX Live 2026);
  skipped with a warning if a future chemfig renames it. An explicit
  `[,coeff]` still wins.

- **Overlong `$$...$$` displays break themselves** (§ after the chemfig
  settings). Pandoc writes `$$...$$` as `\[...\]`; that is now measured
  first. If it fits, the original amsmath `\[ \]` runs unchanged (LR3,
  prelab5 and LR4-5 pixel-identical at 60 dpi). If it is wider than
  `\linewidth`: split at top-level `\qquad` into separate equations, each
  split at its top-level `=` and packed greedily, continuation lines
  starting `= ...` under the first `=` (the layout of QCA LR2's
  hand-written `aligned` in eq:cinaoh). Only brace depth 0 is split, so
  nothing inside `\frac`/`\sqrt`/`\si`/`\text` is touched. A piece that is
  still too wide on its own, or any display containing `\left` (splitting
  would unpair `\left`/`\right`), is scaled down to `\linewidth` with a
  warning. Found needed on QCA LR2, whose two standard-deviation chains ran
  past the margin; both now break into three aligned lines each (p. 6, page
  count unchanged at 12). Numbered `equation`s and hand-written
  environments are not touched. Line spacing is amsmath's
  (`\normalbaselineskip + \jot`), with `2\jot` minimum clearance for tall
  fractions and roots; the stack had to restore `\prevdepth` after each
  unpack, or no interline glue was added at all.

### Fixed

- **`sidefigure`/`sidetable` never wrapped anything.** They were
  `\begin{wrapfigure}…\end{wrapfigure}` inside `\newenvironment`; wrapfig
  starts wrapping with `\aftergroup`, which then fired inside the outer
  environment's group, so the `\everypar` hook it installs was undone at
  `\end{sidefigure}` and the box sat unplaced until `\end{document}`
  flushed it — no warning of any kind. Both reports that used it were
  affected: QCA LR2's KHP printed on p. 12 after the References, LR4-5's
  TBAHS on p. 28. Now calls `\wrapfigure`/`\endwrapfigure` directly, as
  wrapfig's manual prescribes for wrapper environments; reproduced and
  verified in a cut-down LR4-5 document before and after.

## v1.16.1 — 2026-09-23

### Fixed

- **`\procstep` crashed with `! LaTeX Error: Something's wrong--perhaps a
  missing \item.` on any step that suppressed every optional field** —
  `noobs` and `notime` together, with no `expected=`/`extra=`/`mass=`/
  `yield=`/`blank=`/`photo=` key to fill the gap. The macro always opened
  the inner `Lab@procstep@fields` list environment unconditionally, then
  wrote each field's `\item` inline, guarded by its own `\if`; a step
  whose every guard was false opened that environment with literally
  nothing inside before `\end{Lab@procstep@fields}` — an empty
  `itemize`-family list is exactly what LaTeX's own `\@noitemerr`
  mechanism rejects. Reproduced directly, not guessed: found on
  `LR4-5/prelab/prelab5.5.md`'s second `\procstep` call
  (`\procstep[noobs, notime]{Into a 125 or 250 mL Erlenmeyer flask...}`,
  no other keys) — a perfectly legitimate step (nothing worth timing or
  observing) that the package simply couldn't render. Fixed by building
  the field list into a macro first (`\Lab@procstep@fieldlist`, the same
  pattern `\Lab@procstep@extralist`/`extra=` already used) and only
  opening `Lab@procstep@fields` at all when that macro ends up non-empty
  — a step with zero fields now renders as a bare checkbox item, same as
  it would if `Lab@procstep@fields` supported an empty body, which
  `enumitem`/`itemize` never has.

## v1.16.0 — 2026-09-21

### Added

- **`\irspectrumcompare`'s own second optional argument, `[none]`** (§15) —
  the same non-floating-placement convention `\irspectrum` has had since
  its own placement-argument addition, now on its two-panel sibling.
  Default stays `[t]`, so every existing call (LR3's three) is unaffected.
  Found needed on `LR4-5/prelab/prelab5.md`: a call placed deliberately
  right after a procedure's "Cleaning up" paragraph, immediately before a
  `\pagebreak`, specifically to fill that page's own measured 6.97in of
  trailing blank space — plain `[t]` instead floated the figure to the
  TOP of the page, ahead of the `\procstep` text preceding the call in
  the source, leaving it visually disconnected from its own context with
  a dead gap between its caption and the text below (confirmed by
  rendering both ways, not guessed). `[none]` prints the figure exactly
  at the call site instead — same trade-off \irspectrum's own `[none]`
  already documents: it can never float to a page with more room, so
  sizing it to the space it's meant to fill (an ordinary `height=` in the
  first optional argument) is now the caller's job. See `\irspectrumcompare`'s
  own doc comment in `nulabreport.sty` for the full writeup.

---

## v1.15.0 — 2026-09-21

### Added

- **`\procstep`/`\proclist`/`\procheader`/`\proccleanup`** — pre-lab
  bench-record checklist macros (§16), replacing the hand-typed
  `- Obs: ______` / `- Time: ______` sub-bullets `LR4/prelab/prelab4.md`'s
  original style needed under every procedure step. `\procstep[keys]{text}`
  renders a checkbox, the step text, and exactly one Obs: and one Time:
  line by default — structurally enforcing the "one step, one action, one
  timestamp" rule `backups/prelab-checklist-macro-request.md` asked for,
  rather than relying on remembering to split a multi-action bullet by
  hand. Optional keys: `expected`, `noobs`/`obslabel`, `notime`/`timelabel`,
  `photo`, `mass`, `yield`, `blank`, `extra` (repeatable). See
  `backups/findings.md` in the LR4-5 prelab folder for the design
  rationale and the pandoc-fencing investigation behind the "write step
  text in literal LaTeX, never markdown `*asterisks*`" rule the macro's own
  doc comment states.
- **`prelab` now defaults `furniture=false` and switches to
  `\pagestyle{plain}`** (§5), instead of every pre-lab document calling
  `\labsetup{furniture=false}` itself: a pre-lab checklist has never wanted
  the department letterhead/footer badge, and `\pagestyle{empty}` (the
  package's own default, since the footer badge is normally the only place
  `\thepage` is drawn) would otherwise leave a furniture-less document with
  no page numbers at all. Still an overridable runtime key, not a hardwired
  check — `\labsetup{furniture=true}` after loading the package restores
  the full letterhead for a `prelab` document that wants it.
- **`prelab-metadata.yaml` / `prelab-preamble.tex`** — shared, symlinked
  (not copied, unlike `metadata.yaml`/`preamble.tex`) pandoc metadata and
  preamble for pre-lab documents, mirroring the full-report pair. A
  document using them needs only a `title:` field of its own. Migrates
  `LR4-5/prelab/prelab5.md` off its original standalone ad hoc
  `header-includes` (chemfig/mhchem/chemmacros/siunitx/tikz — all already
  `\RequirePackage`d by `nulabreport.sty` itself) onto
  `\usepackage[prelab]{nulabreport}`, giving it `\procstep` and direct
  `\prelabphysical`/`\prelabhazards` access to the shared `chemicals.tex`
  entries instead of a hand-typed markdown table.
- **`nulab.bib`: generic `pubchem`/existing `crc97` keys for pre-lab
  citations** — a pre-lab cites `[@pubchem]`/`[@crc97]` once, in the
  sentence introducing a table (matching `prelab4.md`'s own convention,
  with per-compound CID/database traceability in an HTML comment, not the
  bib entry itself), never the labreport-only `pubchem-<compound>`/
  `pubchem-<report>` keys (§7's one-combined-entry-per-report convention).

### Fixed

- `chemicals.tex`'s `sodium-hypochlorite` entry had an unbraced comma in
  its `name` field (`\ce{NaOCl} (aq., bleach)`) — broke `keyval` parsing
  the moment anything actually loaded `chemicals.tex` and used the entry
  (`Package keyval Error: bleach) undefined`), caught while building the
  `\usepackage[prelab]{nulabreport}` migration above, not by the entry's
  own addition earlier the same day. Braced, per the file's own header
  rule ("a value containing a comma must be `{braced}`").

## v1.14.8 — 2026-09-20

### Changed

- `\chemfig` `cram width` is now `0.6ex` (the default 1.5ex was flagged as
  too thick) and `bond join` is now true by default
- `multicol` is now among required packages

## v1.14.7 — 2026-09-18

### Added

- **`\irspectrum`'s second (placement) argument, added in v1.14.6, now also
  accepts the value `none` — renders non-floating** (`\begin{center}`/
  `\captionof{figure}` instead of a `figure` environment, the same
  pattern already validated and spacing-fixed for `center` in sec. 7c
  above). A real placement letter (`[t]` etc.) was tried first for LR3's
  appendix and reverted as the wrong fix: a genuine float can reorder
  relative to surrounding text, and with several `\irspectrum` calls each
  meant to sit right after their own bullet point, that scrambled the
  pairing (four bullets ended up in a row on one page, their own figures
  reshuffled onto a different page, the exact "analysis → spectrum,
  analysis → spectrum" order a caller doing this is trying to get).
  `[none]` keeps `[H]`'s guarantee that nothing ever reorders (still
  strict source-order rendering) while fixing what actually needed
  fixing: unlike `[H]` — a real, if pinned, float, still inserted through
  the float-placement system — a non-floating block that doesn't fit the
  remaining page just starts a fresh page for itself under ordinary TeX
  page-breaking, the same as any other oversized paragraph-level box,
  without `[H]`'s "doesn't fit here, wastes the remaining space instead
  of moving on" failure (the same mechanism already fixed for
  `\irspectrumcompare` in v1.14.3, now also possible to avoid here without
  giving up strict ordering). Internals refactored to share one copy of
  the tikzpicture/axis body (`\Lab@irspectrumplot`) between the float and
  non-floating render paths, rather than duplicating it. `[H]` stays the
  default; LR3's appendix passes `[none]` explicitly.

## v1.14.6 — 2026-09-18

### Added

- **`\irspectrum` takes a second, optional placement argument** —
  `\irspectrum[pgfplots options][placement]{csv}{y-axis label}{peaks}
  {caption}`, default `H` (identical to every call before this version;
  `\NewDocumentCommand`'s `O{H}` reproduces the old hardcoded `[H]`
  exactly when only one bracket is given, so nothing existing changes).
  Needed converting the macro from `\newcommand` to xparse's
  `\NewDocumentCommand` (xparse was already loaded transitively — several
  other macros in this file already use it). Motivated by LR3's appendix,
  which packs several `\irspectrum` calls close together (one right after
  each unknown's own bullet point) — `[H]` there hit the exact same
  "doesn't fit the remaining page, wastes it instead of moving on"
  failure already fixed for `\irspectrumcompare` in v1.14.3, same
  mechanism, different macro. `[H]` stays the default: it's still right
  for a single `\irspectrum` surrounded by its own subsection (Figures 1/
  3/5 in LR3's own body), and for any use inside `landscape`, where only
  `[H]` can be trusted (a real float can't move sensibly across that
  macro's page-dimension swap). Pass `[t]` explicitly only where several
  sit close together outside `landscape`, as LR3's appendix now does.

## v1.14.5 — 2026-09-18

### Fixed

- **`\irspectrumcompare`'s v1.14.3 fix ([H]→`[tbp]`) still left every
  comparison figure landing alone on its own page, wasting the ~50% of
  the page it didn't need** — the author caught, by eye, that the figure took a
  whole page when it's only about half a page tall, and asked why the
  following text wasn't filling the rest instead of leaving it blank
  (pinned to the top, per v1.14.4, doesn't change THAT it's alone, only
  where the blank space sits). Root cause, found with `\tracingpages`: the
  `p` (dedicated float page) fallback in `[tbp]` is a genuinely different
  LaTeX code path from ordinary top-of-page placement — once a float ships
  via a floats-only page, the kernel forces a page break (`p=-10000`
  penalty) immediately after it, regardless of how much of the page the
  float actually used. Fix: `[tbp]` → `[t]` (drop the `p`/`b` fallbacks,
  forcing the kernel to keep retrying top-of-page placement on later pages
  instead of ever taking the floats-only-page route). Verified real
  effect, not assumed: two of LR3's three comparison figures now correctly
  share their page with the table/prose that follows, and the document
  gained a full page back.
- **Not fully fixed**: one of the three (the first, following a table that
  itself spans a page break) still lands alone even under `[t]`. Tried and
  ruled out, all confirmed by direct rebuild+measurement: `\topfraction`/
  `\textfraction`/`\floatpagefraction` tuning (no effect), `\raggedbottom`
  (no effect, identical to `\flushbottom`), a `\FloatBarrier` immediately
  after the preceding table (zero effect — byte-identical output),
  shrinking the figure to as little as 4.8cm/panel (still didn't share,
  at a real readability cost that isn't worth paying for something that
  doesn't work anyway). `\tracingpages` shows `\pagegoal` already
  anomalously reduced exactly where this float is retried, which the
  other two comparison figures don't show — genuinely not isolated before
  this shipped; see the full experimental record (every command run, every
  measurement) in LR3's own `backups/review/findings.md` and the extended
  comment above `\irspectrumcompare` in `nulabreport.sty` for what to try
  next (a minimal standalone reproduction outside the full report, not
  attempted here for lack of time).

## v1.14.4 — 2026-09-18

Backup taken before this round:
`_superseded/nulabreport.sty.pre-fptop-centering.20260918-*.bak`.

### Fixed

- **A page made up entirely of float material (nothing else fits beside a
  large `\irspectrumcompare`, so it lands alone) was vertically CENTRED on
  the page** — plain LaTeX kernel default: `\@fptop`/`\@fpsep`/`\@fpbot`
  (the skip glue above/between/below floats on such a page) are all `0pt
  plus 1fil` out of the box, equal infinite stretch both sides. Found
  immediately after v1.14.3's `[H]`→`[tbp]` change fixed the mid-text
  blank-hole bug: the author caught, by eye, that the figure now read as centred
  (~161pt above, ~170pt below) rather than pinned to the top with slack
  only below. Confirmed independent of `\flushbottom`/`\raggedbottom`
  (identical pixel measurements under both — a different mechanism from
  the page-filling one `\flushbottom`'s own comment, §1, documents; do not
  conflate the two). Fixed the standard way: `\setlength{\@fptop}{0pt}`,
  `\setlength{\@fpbot}{0pt plus 1fil}` — these are skip *registers*, not
  macros; a first attempt with `\renewcommand` faulted "Missing number,
  treated as zero." Verified by direct pixel measurement: the leading gap
  dropped from ~161pt to ~10pt (ordinary top margin), full leftover space
  now collects below the caption only. See LR3's own
  `backups/review/findings.md` for the measured before/after.

## v1.14.3 — 2026-09-18

Backup taken before this round:
`_superseded/nulabreport.sty.pre-irspectrumcompare-float.20260918-*.bak`.

### Fixed

- **`\irspectrumcompare` placed `[H]` (float.sty, "print exactly here,
  never move") left a large fixed blank region earlier in the page —
  before the paragraphs/table preceding the call in the source — whenever
  the two-panel figure (height=6.2cm per panel + separation + caption,
  close to a full text page) didn't fit the remaining space on the current
  page.** Found on LR3 (CHEM212L), which added three of these in one
  review-response pass: two pages ended up with a 247pt and a 333pt blank
  hole respectively, reported by the author as "gap before/after" a figure/table
  by eye. Diagnosed with real compile access (a cloud session without
  shell access had first, reasonably, suspected `\flushbottom`'s
  documented page-filling stretch — see this file's own `\S7` `\flushbottom`
  entries below and `nulabreport`'s `CLAUDE.md` §7 — since that mechanism
  is real and does produce comparable symptoms elsewhere in this package's
  history). Confirmed NOT that, by direct experiment rather than
  inference: forcing `\raggedbottom` instead left both blank regions
  unchanged (247→242pt, 333→329pt — noise, not a fix), while removing the
  offending `\irspectrumcompare` call outright removed its associated
  blank region completely. Root cause is `[H]`'s interaction with the
  engine's page-builder when a float that size can't fit — not fully
  isolated to one exact TeX primitive, but the causal link to `[H]` +
  this macro's size is proven, not guessed. Fix: `[H]` → `[tbp]` for
  `\irspectrumcompare` only (real floats move an oversized figure to the
  top of the next page as a clean unit instead). `\irspectrum` (the
  single-panel spectrum, ~9.5cm tall) is untouched — it has never shown
  this failure and is sometimes used inside `landscape`, where `[H]` is
  still the documented, deliberate choice (a real float cannot be trusted
  to move sensibly across that macro's page-dimension swap). See LR3's own
  `backups/review/findings.md` (2026-09-18) for the full page-by-page
  measurements this was diagnosed from.

## v1.14.2 — 2026-09-16

Backup taken before this round:
`_superseded/nulabreport.sty.pre-unknownplural.20260916-235105.bak`,
`nulabreport-manual.tex.pre-unknownplural...bak`,
`CHANGELOG.md.pre-unknownplural...bak`,
`pdfmd.py.pre-unknownskey.20260916-235642.bak` (`~/dev/python-projects/pdfmd.py`,
outside this package).

### Added

- **`unknown:` now switches between "Unknown"/"Unknowns" by itself,
  following v1.14.0's addition of the field.** A student is sometimes
  assigned one unknown sample, sometimes several (comma-separated, same
  convention as `instructor`) — a fixed "Unknown:" label read wrong for the
  plural case. New `\LabUnknownLabel` (`nulabreport.sty`, expl3) counts
  `\LabUnknown`'s comma-list items with a generated `\clist_count:o`
  variant (`\clist_count:n` alone does not expand its argument, so it never
  saw past the bare `\LabUnknown` token — caught by an actual build:
  "Undefined control sequence" on `\clist_count:o` before the variant was
  generated) and prints "Unknowns" when there is more than one, "Unknown"
  otherwise; `\LabIfSet` in `\LabTitlePage` now calls it instead of the
  hardcoded label. `unknown: 3` still renders `Unknown: 3`; `unknown: "1,
  2"` renders `Unknowns: 1, 2`. Verified both ways with an actual xelatex
  render, not just by reading the macro.
- **`unknowns:` (plural) accepted as an alias for the same front-matter
  key, in `pdfmd.py`'s `DOCUMENT_LATEX_KEYS`.** Both spellings translate to
  `\LabUnknown` — write whichever reads right for a singular or plural
  value. Verified end-to-end through `pdfmd.py` itself (not a hand-rolled
  `\renewcommand`): `unknowns: "1, 2"` in a report's own front matter builds
  and renders `Unknowns: 1, 2`.

---

## v1.14.1 — 2026-09-16

Backup taken before this round:
`_superseded/nulabreport.sty.pre-barefootercaption.20260916-183555.bak`,
`CHANGELOG.md.pre-barefootercaption.20260916-183555.bak`.

### Fixed

- **`\labsetup{captions=bare}` had silently regressed to an inline caption**
  -- v1.9.0 introduced it as a shipout-time footer overlay (`\Lab@figcaption`
  storing the caption text via `\gdef\Lab@barefootertext`, drawn by a
  second `\AddToShipoutPictureFG` registration pinned near the page's
  bottom edge, deliberately chosen over an inline caption because an inline
  one left the plot in the upper two-thirds of the page with dead space
  below -- see that entry). At some point since, `\Lab@figcaption`'s bare
  branch had been replaced with a plain `\par\nobreak {...\itshape #1\par}
  \vspace{2pt}` -- no overlay, no `\Lab@barefootertext`, no
  `\LabBareFooterGap` (both macros were gone from the file entirely).
  Nothing in this CHANGELOG or in `\Lab@figcaption`'s own comment recorded
  a decision to change it back to inline; it just quietly reverted the
  exact thing v1.9.0's entry explains rejecting. Found 2026-09-16 building
  an 11-spectrum peer-share PDF (LR4) and comparing it, pixel-for-pixel,
  against a reference build
  (`LR3/ir_unknowns/IR_unknowns_lab2.pdf`): the reference's caption sits
  ~0.35-0.45in above the true page bottom edge; the regressed build left
  ~0.65in of empty space below the caption instead, with the caption
  crowded up against the axis label -- exactly the "unbalanced" complaint
  the original bottom-pinning fix was written to solve. `\LabBareFooterGap`
  is restored, set equal to `\LabHeaderTop` (the same footer-zone value
  already used for the ordinary furniture footer's own bottom edge,
  matched deliberately rather than independently re-measured) rather than
  hand-picked from the pixel measurement, since the two are meant to line
  up whether or not furniture is on. Verified by rebuilding the same
  11-spectrum document and re-measuring: caption baseline now lands in the
  same zone as the reference build, not against the axis label.
- **`docs/CHANGELOG.md` alone is not enough of a paper trail for a feature
  like this to survive a refactor.** Whoever removed the overlay presumably
  had *some* reason, or simply didn't realise `\Lab@figcaption`'s bare
  branch was live production code rather than a leftover draft -- either
  way nothing else in the package flagged the change as intentional. No
  process fix applied here beyond restoring the feature and writing this
  entry; flagged for whoever next touches `\Lab@figcaption` or the
  furniture/eso-pic overlays to read this section before "simplifying"
  either one again.

## v1.14.0 — 2026-09-16

Backup taken before this round:
`_superseded/nulabreport.sty.pre-unknownfield.20260916-232803.bak`,
`nulabreport-manual.tex.pre-unknownfield...bak`,
`CHANGELOG.md.pre-unknownfield...bak`,
`pdfmd.py.pre-unknownfield...bak` (the last is `~/dev/python-projects/pdfmd.py`,
outside this package).

### Added

- **`unknown:` front-matter field, `titlepage` layout only.** Renders
  `Unknown: <value>` just above the Performance Date / Submission Date lines
  near the bottom of the separate title page — the assigned unknown-sample
  number that recurs across both QCA (titrations) and orgchem (unknown-ID)
  reports but has no fixed spot on the departmental Word form, so (like
  `course`/`section`/`instructor`/`performed`) it only exists on
  `\labsetup{titlepage}`. New macro `\LabUnknown` (empty by default, dropped
  entirely via `\LabIfSet` when unset — same pattern as every other optional
  title-page field). `unknown` was added to `DOCUMENT_LATEX_KEYS` in
  `pdfmd.py` alongside `experiment`/`group`/`course`/`section`/`instructor`/
  `performed`, so it is translated to `\renewcommand{\LabUnknown}{...}` the
  same way those already were — a bare `pandoc` invocation still needs it
  passed as a second header file (see CLAUDE.md §5 on why bare `pandoc` is
  never equivalent to `pdfmd`).
  Placement: added directly above the existing `\vfill` + two-date-line
  block in `\LabTitlePage` (`nulabreport.sty`), inside the same
  bottom-anchored group. Since `\vfill` sits *above* the whole block, not
  between its lines, adding `Unknown:` there pushes the block up by one
  line's height and leaves the previously-measured Submission Date baseline
  exactly where it was (see the `\vspace{-0.2in}` measurement note already
  in that macro) — no new geometry measurement needed.

---

## v1.13.3 — 2026-09-16

Backup taken before this round:
`_superseded/nulabreport.sty.pre-tablewidths.20260916-203431.bak`,
`nulabreport.lua.pre-tablewidths...bak`, `CHANGELOG.md.pre-tablewidths...bak`.

### Fixed

- **`\chemicals{...}`'s Solubility column crowded solubility values
  ("245 g/100 g", "35.5 g/100 g") flush against the following column's
  rule**, no breathing room before the "g"/"mL" unit. NOT the header
  hyphenation ("Solubil-/ity/in water") — that's intentional, same idea as
  "Flamma-"/"bility" a few columns over, and was NOT touched. Measured
  directly: \settowidth in \footnotesize against this document's own
  preamble gives "245 g/100 g" = 48.3pt, needing more than the old column's
  35.52pt of usable content width (0.108\LabTblW minus 2\tabcolsep). Widened
  Solubility .108 -> .155, taking the same amount back out of Hazards
  (.328 -> .281) that an earlier revision (see the comment above the `Q`
  columntype) took FROM the numeric columns INTO Hazards — Hazards has
  the room to give up a bit again. Density (.082) is unchanged; its header
  hyphenation is the same intentional pattern and its body is a bare
  4-character number with nothing to crowd. Reported by the author from a real
  render (relayed via another session's read-through) that also flagged
  Table 2 (below) in the same pass.
- **A short, all-numeric `Table` from the Lua filter (no explicit column
  widths, e.g. a 4-column results table: sample #, two masses, a
  percentage) was stretched to the FULL page width**, reading sparse with
  large gaps between short values — despite `nulabreport.lua`'s own
  `colspec()` already being written specifically to avoid this (size such a
  table to its natural l/c/r content width instead of `\LabTblW`, see its
  own doc comment). Root cause was NOT in this package: **`pdfmd.py`** (the
  external pandoc wrapper this package's reports are built with, not part
  of nulabreport) auto-applies its own generic table-width Lua filter to
  every LaTeX-family render, rewriting any column with a `nil`/default
  width into an explicit numeric fraction — unconditionally, on EVERY table
  with any default-width column, not only ones that actually risked
  overflowing a page margin. That filter runs BEFORE `nulabreport.lua` on
  pandoc's command line, so by the time this package's own `Table()` ran,
  `colspec()` saw `given = 4` (all four columns already fraction-assigned)
  instead of `given = 0`, and took the fixed-width, full-`\LabTblW`-stretch
  branch instead of the natural one — defeating the whole point of that
  branch existing. Confirmed by direct measurement, not inference: swapping
  the real (long) caption for a one-word placeholder in an otherwise
  identical rebuild collapsed the table to its correct natural width, and a
  fresh compile of the exact same generated `.tex` via `lualatex` directly
  (bypassing `pdfmd.py` entirely) ALSO gave the correct narrow result —
  isolating the discrepancy specifically to `pdfmd.py`'s own pandoc
  invocation, not this package or the underlying LaTeX. **Fixed in
  `pdfmd.py` itself** (not here): its `TABLE_WIDTH_LUA_FILTER` now only
  rewrites a table's column widths when the table's estimated natural
  width (a character-count heuristic, already computed for the proportions
  it assigns) would actually exceed a reasonable one-line budget for a
  standard document — a short numeric table under that budget is now left
  alone, `nil` widths and all, exactly as `nulabreport.lua`'s own
  `colspec()` was already designed to receive. See `pdfmd.py`'s own
  `TABLE_WIDTH_LUA_FILTER` comment for the full writeup; nothing in THIS
  package changed for this half of the fix. If a future report sees this
  same "short table stretched full-width" symptom again, check `pdfmd.py`'s
  version/patch state before re-diagnosing `nulabreport.lua` — this exact
  investigation cost real time because the symptom looks, from inside a
  nulabreport report, exactly like a bug in this package's own table code.
- `labtabularbt` (used by every Lua-filter-generated booktabs table, i.e.
  `table_booktabs` in nulabreport.lua) now also sets longtable's own
  `\LTcapwidth` (`\labsetup{tablecapwidth=...}`, a *fraction* of
  `\linewidth`, default `0.5`) — found necessary independent of the
  `pdfmd.py` bug above: `\caption{...}` placed as a table's own first row
  (this package's deliberate page-break-safety choice, see the long comment
  above `table_booktabs`) is measured by longtable against `\LTcapwidth`,
  which longtable itself defaults to a wide, effectively unconstrained
  value — so a caption long enough to need real line-breaking could ALSO,
  independent of the `nil`-width bug above, force a natural-width table's
  columns to stretch to match. Confirmed both bugs were real and additive
  by testing each fix in isolation before combining them.

## v1.13.2 — 2026-09-16

Backup taken before this round: `_superseded/nulabreport.lua.pre-displayresidual.
20260916-topic2.bak` (the .sty/.md backups from v1.13.1 above already cover the
.sty; this round's .sty change is comment-only, see below).

### Fixed

- **The equation/`$$` above-vs-below asymmetry flagged as investigated-but-
  unresolved in v1.13.1 is now actually fixed — at the pandoc/Lua-filter
  level, not in `nulabreport.sty`.** the author confirmed by screenshot that some
  `$$` blocks looked fine and others didn't; that inconsistency was the clue
  that finally cracked it (see `nulabreport.sty` \S7b for the complete,
  much longer story — two more failed mechanisms this round alone, kept
  there rather than repeated here). Short version: `nulabreport.lua` now
  rewrites the source text of every `equation`/`equation*` RawBlock, and of
  a paragraph containing nothing but one `$$...$$`/display-math node (which
  pandoc already turns into `\[...\]`), to include a literal
  `\par\nointerlineskip` immediately adjacent to the display on both sides —
  the one mechanism confirmed exact (adapts to any content height, unlike a
  guessed length) AND safe (no TeX macro touched, so no TeX mode to get
  wrong) after two full rounds of failed alternatives. Measured on this
  report's own Sample-1→2 `$$` transition: before-gap 19.3pt → 11.6pt,
  after-gap 7.6pt → 9.0pt (ratio ~2.5:1 → ~1.3:1). Visually confirmed no
  collision anywhere in a full rebuild of LR1's actual `report.md` —
  including the two contexts that broke earlier attempts this same session
  (three numbered equations back-to-back with no prose between them, and a
  tall `\sum_{i=1}^{n}` equation) — not just an isolated test.
  `nulabreport.sty` \S7b is now a documentation-only postmortem of what was
  tried and why it lives in the `.lua` filter instead; there is no new
  `.sty` code from this entry.

  **CORRECTION, same day:** the paragraph above describes the intended fix,
  not what actually shipped in the first commit under this version number —
  The author reported "for some reason, nothing changed" and was right: the
  `equation`/`equation*` half of the fix silently did nothing (the `$$` half
  genuinely did work, which is why the bug wasn't obvious from a compile
  error or an exception). Cause: the filter's `RawBlock` handler assumed a
  bare `\begin{equation}...\end{equation}` markdown paragraph becomes a
  top-level pandoc `RawBlock` — a plausible-sounding guess that was never
  checked against the actual AST and turned out to be wrong. Dumping
  `pandoc.write(pandoc.Pandoc({el}), "native")` for every `Para`/`RawBlock`
  showed the real shape: it's a `Para` containing exactly one `RawInline`
  (format "tex"), not a `RawBlock` at all. `RawBlock` is what single-line
  raw commands and this filter's own Lua-generated table markup become, not
  a multi-line raw environment sitting in its own paragraph. Fixed by moving
  the equation-matching logic into the SAME `Para` handler already used for
  `$$` (which checks for a lone `Math`/`DisplayMath` inline instead), now
  checking for either shape. Re-verified the fix for real this time:
  confirmed `\nointerlineskip` actually appears around all 8 equations in
  LR1's generated `.tex` (not just the four `$$`-derived ones), then redid
  the full compile-and-collision-check pass from scratch. Lesson recorded in
  `nulabreport.lua`'s own comment, worth repeating here too: for any future
  filter targeting a specific raw-LaTeX shape, dump the actual AST first —
  do not infer the node type from what seems structurally reasonable, even
  when (as here) the guess is detailed and specific enough to sound
  confident.

## v1.13.1 — 2026-09-16

Backup taken before this session's changes:
`_superseded/nulabreport.sty.pre-displayresidual.20260916-162405.bak` (and a
matching `CHANGELOG.md.pre-displayresidual.20260916-162405.bak`) — from
immediately before the equation-spacing investigation below, i.e. before
`\S7b`/`\S7c` were touched at all. Restore from there, not from `v1.13.0`'s
git/tag state if one exists, if this version needs to be rolled back.

### Fixed

- **External hyperlinks (`\url`/`\href` to an outside address, e.g. a PubChem
  citation link) still rendered LaTeX's default blue** while every
  in-document link (Figure/Table cross-references, `[n]` citations) already
  used `\LabLinkColour`. `\S12`'s `\hypersetup` set `linkcolor`/`citecolor`
  to `\LabLinkColour` but left `urlcolor=blue` — a separate hyperref key,
  simply missed when that override was added (LR1-2, 2026-09-09). Now all
  three use `\LabLinkColour`. Reported by the author from a real LR1 render.
- **`\LabCaptionBegin{figure}` (or `{table}`) alone on its own markdown line,
  caption text starting on the next, splits "Figure N."/"Table N." from the
  caption onto two visible lines.** This exact bug and its cause (pandoc's
  `raw_tex` extension parses a complete, balanced-brace macro call alone on a
  line as its own `RawBlock`; the LaTeX writer always inserts a blank
  line — a real `\par` — between distinct blocks) was already documented in
  `CLAUDE.md` §7 as fixed after biting LR1-2 twice — but the macro's own doc
  comment here in `nulabreport.sty` still showed the broken two-line form,
  and it recurred in a later orgchem report (LR1) as a direct result.
  Corrected the comment to the one-line form and added the pandoc-mechanism
  explanation directly here too, not only in `CLAUDE.md`, since the stale
  comment is very plausibly *why* it recurred. Report-level: LR1's own
  `report.md` had this exact bug, fixed there too.
- **A non-floating figure's `\begin{center}...\end{center}` (the
  `tex/fig-cl-distribution.tex`-style convention, `\input` a plot inside
  `center` rather than a `figure` float) left a visibly huge gap before its
  `\LabCaptionBegin{figure}` caption.** Root cause: `center` expands to
  plain `\trivlist\centering\item\relax`, which uses whatever
  `\topsep`/`\partopsep`/`\parsep` are ambient — the unmodified CLASS
  defaults (10pt/3pt/5pt at 12pt) — because `\S12`'s `\setlist{topsep=0pt,
  ...}` (enumitem) scopes to itemize/enumerate/description only and never
  reaches `center`. The figure's spacing was already meant to be fully
  controlled by the report author's own `\vspace{...}` before the `\input`
  plus `\LabCaptionSkip` (`\S7a`) after it; `center`'s default topsep was
  silently stacking ~10pt on top of both, uncontrolled by either. Fixed by
  zeroing those three lengths specifically inside a redefined `center`
  (confirmed safe: `center` is not used anywhere inside this package's own
  macros, only by report authors for this one convention, so nothing else
  was relying on its default spacing). Reported by the author with a screenshot.

### Investigated, NOT fixed — read before re-attempting

- **The residual above/below asymmetry around a numbered `equation` display
  (flagged as a known, deliberately-deferred issue in v1.12.0 below) was
  investigated at length this session and NOT resolved.** Root cause is now
  fully understood (TeX's automatic interline glue stacking unevenly with
  the already-correctly-equalized `\LabDisplaySkip` registers around a
  display transition — see the long comment at `\S7b` in `nulabreport.sty`
  for the full measurement trail). A working correction was found
  (`\vspace*{-2\baselineskip}` above / `\vspace*{-1\baselineskip}` below,
  empirically tuned, closes the gap to exact equality on a plain equation
  and to a small content-dependent residual on a tall one) — **but every
  package-level way tried to apply it automatically either silently failed
  to help (a synthetic-only test) or, worse, broke real compilation
  outright**: `\pretocmd{\equation}{...}`/`\apptocmd{\endequation}{...}`
  (etoolbox) compiles a real report to a fatal `! Use of \equation doesn't
  match its definition.` — this document's kernel implements `\equation` via
  xparse/`\mathdisplay` internals that a plain token-prepend/append corrupts.
  `\AtBeginEnvironment`/`\BeforeBeginEnvironment{equation}{...}` both fault
  with a TeX mode error before even reaching that point. Full failure list,
  the exact `\meaning\equation` output, and the one mechanism confirmed safe
  (a literal `\nointerlineskip` typed by hand around each equation in a
  report's own `.tex`, not a package-level fix) are documented at `\S7b` —
  do not re-attempt `\pretocmd`/`\AtBeginEnvironment`/`\BeforeBeginEnvironment`
  on `\equation` again without a genuinely new mechanism; all three are
  confirmed dead ends on this kernel, not "maybe worth retrying."
  **`nulabreport.sty` was reverted to a documentation-only state for this
  item** (no live spacing-correction code shipped) after the compile-break
  was caught by rebuilding a real report, not just the isolated test that
  had looked successful.
- **Bare `$$...$$` shows the identical above-bigger-than-below asymmetry**
  (confirmed by the author via screenshot) and is untouched by anything above or
  below: it is TeX's raw math-shift primitive, not a named macro, so there
  is no `\pretocmd`-style hook available without changing `$`'s catcode
  (far too invasive to attempt). Not investigated further.
- Untested: whether `\[ ... \]` (functionally identical rendering to `$$`)
  would behave differently, whether chemmacros' `reaction`/`reaction*`
  (expl3/xparse-generated, likely a similarly hostile patch target as
  `equation`) show the same issue, and the Lua-filter-level angle noted at
  the end of `\S7b`'s comment (rewrite the raw LaTeX text pandoc emits,
  inserting the proven-safe `\nointerlineskip` around every
  `equation`/`reaction` block, instead of patching TeX macros at all —
  flagged as the most promising untried angle, not attempted for lack of
  remaining session time).

## v1.13.0 — 2026-09-14

### Added

- **`prelab` package option** — `\usepackage[orgchem,prelab]{nulabreport}`.
  Swaps `\maketitle` to `\LabPrelabTitleBlock`: just the title (plus a small
  author/date byline if the document's own front matter sets `author:`), no
  Name/Date Performed/Experiment No./Group cover block — a pre-lab checklist
  is prep, not a graded submission, and has none of those fields to fill in.
  Spacing after the title is one tunable length,
  `\labsetup{prelabtitleskip=...}` (default `0.5\baselineskip`) — a manual
  knob was chosen over an auto-shrink-until-it-fits scheme as not worth the
  added complexity for what one line already covers. Independent of
  `form`/`titlepage`; `titlepage` wins if both are given. First draft: the
  procedure/checklist body itself is deliberately NOT this option's
  concern — plain pandoc task lists (`- [ ]`) already do that job, see
  `LR4/prelab/prelab4.md`.
- **`\prelabphysical{ids}{caption}` / `\prelabhazards{ids}{caption}`** (and
  their long-form `prelabphysicaltable`/`prelabhazardtable` environments,
  `\prelabphysicalrow`/`\prelabhazardrow` for one-off rows) — two narrower
  chemicals tables for when hazard/toxicity text runs far longer than a
  report's `\chemicals` row has room for (0.328\LabTblW). Both reuse
  `chemicals.tex`'s existing `\DeclareChemical` library and `\chemical`'s own
  `[field=override]` syntax verbatim, split into a physical-properties table
  (compound/MM/m.p./b.p./density/solubility) and a flammability/hazards
  table (compound/flammability/hazards, hazards getting 0.548 of the row) —
  so a compound declared once for a report is never retyped for its prelab,
  the exact drift trap §7/§8 below already document twice for other files.
  Column fractions are the current `Q` columntype's own eight, regrouped and
  rescaled to 1 per table — derived, not independently measured the way
  `Q`'s were, so treat as a starting point. No `\LabChemBleed` support yet
  (uses the plain, unbled `\LabTblSetW`); add it the way `chemicalstable`
  does if a real render's hazards column needs it. An unknown id warns and
  renders a visible `?? unknown chemical` fallback row instead of raising a
  LaTeX error — see Fixed, below, for why that took real doing.

### Fixed

- **`\chemical`'s unknown-chemical fallback raised "Misplaced \omit" /
  "Incomplete \ifcsname" / "Extra \fi" instead of printing its warning row —
  a real, if previously untriggered, bug, not something new to v1.13.0.**
  Found while building the two macros above and isolating why THEIR
  unknown-chemical branch (same shape, same fallback pattern) failed the
  same way, with a long series of standalone MWEs outside pandoc entirely
  (no real report has apparently ever typo'd a `\chemical` id badly enough
  to hit this branch). Root cause, isolated by elimination — confirmed NOT
  `\multicolumn` (removed it, still broke), NOT `\PackageWarning`/`\typeout`
  specifically (a real but SEPARATE finding along the way — any
  write-side-effect macro inside a longtable row corrupts its multi-pass
  remeasurement the moment the same row shape repeats, full stop, warning
  or no conditional involved), NOT `\@ifnextchar`-style optional-argument
  peeking specifically (a plain mandatory-only `\NewDocumentCommand{}{m}`
  reproduces it too) — but specifically: **a macro defined via
  `\newcommand[n][default]` (`\newcommand[n]` also affected) whose
  OUTERMOST `\if`-family conditional evaluates FALSE, called from inside a
  `longtable` row, desyncs e-TeX's conditional-nesting tracking.** A
  *nested* conditional (the `\ifx` mpbp merge) skipping while the outer
  context is unconditional — exactly what real reports have always done,
  since no real report has ever passed an id that turned out not to
  exist — never triggers it. Full isolation trail (14+ MWEs) is not
  reproduced here; see `CLAUDE.md` §9 for the condensed rule, kept because
  it will bite again if forgotten. Fix: `\chemical`,
  `\prelabphysicalrow`/`\prelabhazardrow` no longer test existence at
  all — they're unconditional now, assuming the id is valid (the nested
  mpbp `\ifx` is untouched and still safe). `\chemicals`/`\prelabphysical`/
  `\prelabhazards` do the existence check instead, once per id, in their
  own `\clist_map_inline` pass BEFORE the table opens (provably safe — nothing
  there is inside a longtable row), dispatching to a new unconditional
  `\Lab@chem@unknown`/`\Lab@prelabphys@unknown`/`\Lab@prelabhaz@unknown` row
  macro for an id that doesn't exist. Direct "long form" callers of the row
  macros (bypassing the wrapper) lose the nice fallback message for a
  typo'd id — `\Lab@ch@load`'s csname auto-vivification renders it as
  quietly-empty cells instead of a visible warning row, not a crash either
  way — flagged, not fixed further, for whoever next touches this.

---

## v1.12.0 — 2026-09-13

### Added

- **Configurable, symmetric vertical spacing** around displays (equations,
  reactions, `$$...$$`), tables and captions, all previously either
  hardcoded or (for display math) genuinely asymmetric by LaTeX's own
  default. Three new lengths, each a `\labsetup{}` key, each used
  identically on BOTH sides of what it governs so the two cannot drift
  apart by construction: `\labsetup{displayskip=...}`,
  `\labsetup{tableskip=...}`, `\labsetup{captionskip=...}`. Defaults keep
  the package's existing visible amount of space (copied from whichever
  side each replaces already used for "after") — not reduced to zero; an
  earlier session tried eliminating this spacing outright and made pages
  read as worse, not better. `\LabCaptionBegin`/`\LabCaptionEnd` (the
  hand-rolled figure-caption pair) and every table environment
  (`labtable`, `labtabular`, `chemicalstable`, `sidebyside`, and the Lua
  filter's grid-table output) now use these shared lengths instead of a
  patchwork of independent `0.3\baselineskip`s.
- **`\LabLinkColour`** — hyperlink/citation colour as a scheme-dependent
  macro (default `nuirred`, same as the IR-spectrum plot line), overridden
  to the exact same maroon as the footer badge under `scheme=word`/genchem.
  Per the author's request: genchem's citation numbers and cross-reference links
  should read as the same house accent colour as the page badge, not a
  separately-chosen red.
- **Genchem grid tables now default an unmarked column to CENTRED content**,
  not left-ragged — `COLTYPE_GRID`/`NATURAL_GRID` in `nulabreport.lua`, used
  only when `tablestyle: grid`. A markdown pipe table never carries
  explicit `:---:` alignment in this package's own usage, so every column
  was rendering ragged-left before this; a full-width grid column is often
  much wider than short numeric/label content, and ragged-left text in a
  wide ruled cell reads as "not centred" even though the table itself
  already spans the full text width. Matches genuine Word "Insert Table"
  output, which is genchem's target house style; orgchem's booktabs path
  (a deliberate v1.7.0 decision, dense data tables) is untouched.

### Fixed

- **`\captionof` used right after `\end{longtable}` — with no enclosing
  real `\begin{...}...\end{...}` environment, which is exactly how
  `labtable`, `chemicalstable` and the Lua filter's grid-table output all
  called it — silently stripped the indentation from every paragraph from
  that point onward, not just the one immediately following, until the
  next sectioning heading.** Reported by the author from a real render; reproduced
  down to a 6-line minimal case with only the vanilla `caption` and
  `indentfirst` packages, nothing of this package involved, confirming it
  is a documented `caption`-package limitation ("Package caption Warning:
  \setcaptiontype outside box or environment") rather than anything specific
  to this file. `indentfirst` (already loaded here) does not cover this
  path — it only patches `\@afterheading`, and whatever `\captionof` needs
  here is a different hook entirely; `\@currenvir` (what the warning
  actually tests) is only ever set by a genuine `\begin`/`\end` pair, never
  by a bare `\begingroup`/`\endgroup`, which is why wrapping the call in
  `\begingroup` (as `labtable`/`chemicalstable` already did) never avoided
  it. Fix: a new `\LabCaptionOf{type}{text}` wraps every `\captionof` call
  in this package in a genuine no-op environment
  (`Lab@captionbox`), confirmed in isolation to remove both the warning and
  the indentation loss before being applied to all three call sites. This
  very plausibly explains long-standing, previously-unexplained
  indentation complaints in past orgchem reports too — `chemicalstable`
  (the Materials/Chemicals table every orgchem report uses) has called
  bare `\captionof` this way since long before this session.
- **Equation/reaction/formula spacing's asymmetry had a genuine, fixable
  structural cause** (see "Added" above): LaTeX's `\abovedisplayshortskip`
  and `\belowdisplayshortskip` — the "short" variants used whenever the
  line immediately before/after a display doesn't reach the full measure —
  are different lengths in every standard class (12pt size: 0pt vs 7pt),
  which the package had never overridden. All four registers are now
  forced equal via `\labsetup{displayskip=...}`'s machinery, applied at
  `\AtBeginDocument` specifically because amsmath (pulled in by chemmacros,
  loaded much later in this file) resets these as part of its own setup —
  an inline call at load time was silently overwritten before this was
  found. Verified directly (not assumed): traced all four registers'
  actual values at `\begin{document}` and confirmed they are now identical.
  A smaller residual gap (roughly one line's worth) remains and is NOT
  fixed here: it comes from TeX's own interline-glue calculation, which
  depends on the differing height/depth of a text line versus a math
  display's own box, confirmed independent of `\flushbottom`/`\raggedbottom`
  (identical in both). Eliminating that would need a per-display
  box-height-normalization hack, a materially bigger and riskier change
  than this fix, for a purely cosmetic residual — flagged for whoever
  revisits this, not attempted here.

## v1.11.2 — 2026-09-13

Replaces v1.11.1's footer rule/badge fix, which was measurably a no-op (it
changed a sibling `\rule`'s own height, which a `\colorbox`'s content-based
sizing turned out not to respond to the way assumed) rather than the earlier
v1.11.1 change misfiring in the *harmful* direction — that one was v1.11.1's
OTHER bug, already fixed within v1.11.1 itself.

### Fixed

- **The strapline rule now sits with its own TOP edge level with the maroon
  badge's top edge** (measured: 0.001 pt apart), not merely touching it near
  the centre of its stroke weight. Two earlier approaches were tried and
  rejected on the same page before this one, each confirmed by measuring the
  actual PDF operators rather than assumed:
  1. Giving the rule extra height/depth via its own optional lower argument
     (`\rule[-x]{w}{h}`) does nothing to its gap with what follows — TeX's
     box model converts the shift directly into a matching height/depth
     change, so `\nointerlineskip`'s stacking arithmetic reproduces the same
     gap regardless of the shift amount.
  2. Growing the badge's own `\colorbox` content via a sibling zero-width
     `\rule` (v1.11.1) measurably did nothing to the rendered badge — some
     other factor in how `\colorbox` sizes itself from mixed content
     defeated the intended max()-of-siblings effect, not caught before
     release because the only check made was "does the harmful over-inflated
     version regress to a safe size," not "does the corrected version
     actually move anything."
  The fix that actually works: `\raisebox{-\LabRuleW}[0pt][0pt]{\rule{...}}`
  shifts the visible rule down by its own full weight but REPORTS zero
  height and zero depth to the paragraph — the strapline/badge row that
  follows is therefore completely unaffected by the shift, which is what
  makes this approach safe against the exact failure mode that made
  v1.11.1's first attempt strike through the page's last body line.

## v1.11.1 — 2026-09-13

Two real bugs in v1.11.0's `tablestyle: grid` feature, both caught by the author
from an actual rendered report, neither caught by review here beforehand —
and one defensive hardening from the same session.

### Fixed

- **`render_row`'s `grid` parameter did nothing.** The signature and the doc
  comment were added in v1.11.0, but the line that was supposed to append
  `\hline` was never actually written — the function just returned the same
  string regardless of `grid`. A genchem table therefore rendered with a
  rule only where `labtabular`'s own opening `\hline` puts one (the very
  top), plus its usual outer border, and nothing between rows — vertical
  rules present (those come from `colspec`, which WAS correctly fixed),
  horizontal ones mostly absent. Fixed by actually appending `\hline` when
  `grid` is true.
- **A genchem grid table with a caption ate the indentation of the next real
  paragraph — not always the very next one, but the first one after any
  intervening heading.** `table_grid()` appended `\captionof{table}{...}`
  after `\end{labtabular}` with nothing following it, unlike `labtable`
  (its hand-written equivalent), which has always closed with
  `\par\vspace{0.3\baselineskip}` after the exact same `\captionof` call.
  Skipping that left `\captionof`'s paragraph open, and whatever consumed
  that dangling state wasn't the next heading (headings don't seem to reset
  it), just the next genuine paragraph — which made two genchem tables in a
  row look like an unrelated heading-indentation bug on the first pass.
  Fixed by adding the same `\par\vspace{0.3\baselineskip}`.
- Neither bug is a defect in `report.md`'s own tables *by itself* — a third,
  separate authoring mistake compounded them there: writing the caption as
  its own `*Table N. …*` markdown paragraph, rather than pandoc's native
  table-caption syntax (a `: caption text` line touching the table), meant
  `tbl.caption` was empty for every table in that report and neither code
  path's caption logic ever ran at all. All three had to be fixed together
  before a genchem table matched the intended design.

### Added

- **The footer's strapline rule and the maroon badge fill now deliberately
  overlap by half the rule's own weight**, rather than merely sharing a
  coordinate. Investigated after the author reported the rule sitting visibly above
  the badge: rendering at 600 dpi and reading the actual PDF drawing
  operators both confirmed the two already agree to within 0.001 pt — but
  the rule renders as a STROKED line (LuaTeX's own handling for a rule this
  thin, not a package choice) while the badge is a plain FILL, two different
  PDF painting operators that can still show a hairline anti-aliasing seam
  in a renderer that treats them differently, even at that level of
  coordinate agreement. Not reproduced in any render checked here, but
  costs nothing visually to close outright: the badge's `\colorbox` now
  contains an invisible zero-width `\rule` taller than `\LabBadgeH` by
  `\LabRuleW/2`, which extends the FILL half a hairline into the stroke's
  own territory without moving the page number (still centred in the
  unchanged `\LabBadgeH`) or the badge's measured width/bottom edge
  (confirmed: `\dp\LabFootWhole`, which the whole footer's page position is
  anchored from, is unaffected — only the badge's height above its own
  baseline changed).

## v1.11.0 — 2026-09-13

Further correction from the same CHEM101L stress-test session as v1.10.0,
after the author reviewed the first genchem render against their own knowledge of the
real departmental style.

### Added

- **`tablestyle: grid` (metadata.yaml key)** — genchem's own table house
  style: every ordinary markdown table renders as a full Word-style ruled
  grid with its caption centred and BELOW, instead of orgchem's booktabs
  with the caption above. This is not a reversal of the v1.7.0 booktabs
  decision — that comparison was made against orgchem's own corpus (a dense
  numeric table read as closer to illegible fully gridded) and still holds
  there. Genchem was never compared the same way because no genchem report
  had gone through this package before v1.10.0; every genchem report on file
  was produced in Word, where a plain "Insert Table" IS a full grid, so that
  is the house style genchem's own reports are expected to match. Implemented
  in `nulabreport.lua`'s `Table()`, which now reads the style from `Meta()`
  (the pandoc-AST stage, ahead of `\usepackage[genchem]`, which the Lua
  filter never sees) and branches to a new `table_grid()` — the pre-v1.7.0
  `labtabular` environment plus `\captionof{table}{...}` after `\end`,
  reusing the exact caption mechanism `\chemicals{}`/`chemicalstable` already
  has — instead of `table_booktabs()` (the unchanged v1.7.0 path, factored
  out of `Table()` but behaviourally identical). Default remains booktabs;
  orgchem/qca/biochem need no changes.
- **`\LabScanFigure`'s caption is now optional** (`\LabScanFigure{path}` /
  `\LabScanFigure{path}[caption]`, via `\NewDocumentCommand{}{mo}`), default
  none. v1.10.0 shipped it with a MANDATORY caption, wrongly carrying over
  orgchem's convention (its own scanned/drawn figures, e.g. the Palleros
  ones, are captioned and cross-referenced) onto genchem's Appendix, where
  the reference corpus's own worksheet scans carry no "Figure N." caption at
  all — they are raw pages, not numbered figures the prose refers back to.

### Fixed

- **The maroon footer badge's page number is now black, not white**, under
  `scheme=word` (and therefore under genchem's default, set in v1.10.0).
  Corrected from the author's own reading of the real departmental template; the
  earlier white was carried over unchecked from the black/gold schemes,
  where white is correct against a dark badge — word's badge is a lighter
  maroon that wants black text instead. See `\Lab@scheme@word`.

### Investigated, not reproduced

- **A reported footer-rule/badge vertical-alignment mismatch** ("the rule
  sits slightly higher than the top of the badge box") was checked by
  rendering a real report at 300 dpi and inspecting the rule-to-badge
  junction pixel-by-pixel (the same method §3 of CLAUDE.md prescribes): the
  rule's bottom edge and the badge's top edge land on the same row, with a
  clean, flush corner where the rule's right end meets the badge's top-left
  corner — no gap or step at any zoom level checked. Not fixed here because
  nothing reproduced; flagged for whoever next hears this report, with the
  exact page/build it was seen on, so it can be measured rather than guessed
  at a second time.

## v1.10.0 — 2026-09-13

### Added

- **`genchem` now also defaults the colour scheme to `word`** (maroon footer
  badge, raster `nu-logo.png` header logo) instead of leaving it on the
  package-wide default of `black`. Not a measurement: the author's explicit
  instruction while stress-testing the package on its first CHEM101L report —
  every genchem report is submitted on the departmental Word form itself, so
  it should carry that form's own colours without a separate
  `\labsetup{scheme=word}` line in every genchem course's `preamble.tex`.
  `orgchem`/`qca`/`biochem` are unaffected; a report can still override the
  default afterwards with `\labsetup{scheme=...}`.
- **`\LabScanFigure{path}{caption}`** — a genchem Appendix is a run of
  photographed/scanned lab-manual worksheet pages, not the drawn figures an
  orgchem Appendix uses, and until now embedding one meant hand-rolling
  `\begin{figure}[H]...\includegraphics...\LabCaptionBegin{figure}...
  \LabCaptionEnd\end{figure}` in every report — exactly the "every piece of
  raw LaTeX a report needs is a failure of the package" case the house style
  otherwise avoids. Scales the scan to the full text width, caps its height at
  `0.85\textheight` with `keepaspectratio` so one tall portrait scan can never
  grow past a page and collide with the footer overlay, and reuses
  `\LabCaptionBegin`/`\LabCaptionEnd` so its caption looks identical to every
  other figure/table caption in the house style. Like `\irspectrum`, it must
  be called from inside a fenced ```` ```{=latex} ```` block — a bare call in
  markdown is truncated at the first mandatory brace group.

## v1.9.2 — 2026-09-12

### Housekeeping

- **Package directory reorganized — top level cut from 22 entries to 16, none
  of it behavioural.** Two passes, both verified with `dependencies/smoke-test.sh`
  (all three engines, all three layouts, all three colour schemes) and a real
  rebuild of a live report (LR3) afterward, not just inspected by eye:
  1. `dependencies/` itself was a flat mix of build scripts, vendored
     third-party sources, one-off dev scripts, and reference images under one
     name that fit none of them. Split into `dependencies/vendor/{chemfig,fonts}`
     (third-party, pinned), `dependencies/reference/` (logo comparison renders,
     provenance only), and promoted `parse_vqud.py`/`spa_peaks.py` — which
     aren't build dependencies at all, they're data-processing tools the author runs
     — to a new top-level `tools/`.
  2. The package root had everything at one level: the style, its data files,
     three logo binaries, the manual (`.tex`+`.pdf`), and three docs files, all
     flat. Split into `docs/` (`CHANGELOG.md`, `LOCAL-NOTES.md`,
     `nulabreport-manual.tex`/`.pdf`) and `assets/` (the three `nu-logo*`
     files); `dependencies/LR_sample.md` moved beside the scripts that
     actually use it (`smoke-test.sh` builds it).
     **What stayed at the root, and why:** `nulabreport.sty`, `nulabreport.lua`,
     `chemicals.tex`, `nulab.bib`, `nu-labreport.csl`, `metadata.yaml`,
     `preamble.tex`, `install.sh` — the files a report-building pipeline
     actually touches every time, several of them the *target* of symlinks
     that already exist in report folders elsewhere on disk (confirmed by a
     full search of the user's home directory before moving anything: two
     symlinks to `nulabreport.lua` — `~/Downloads/LR3` and the live
     `CHEM212L/labreports/LR1-2` on OneDrive — plus one each to
     `metadata.yaml` and `nulab.bib` from LR3). None of those four files
     moved, so none of those symlinks needed touching.
     `CLAUDE.md` also stayed at the root, for a different reason: Claude
     Code auto-loads a project's `CLAUDE.md` only from the project root, not
     from a subdirectory, so moving it would silently stop future sessions
     from reading it.
  Verified kpathsea resolves a file recursively inside `TEXMFHOME` before
  relying on it for the logo/compound-library moves (`kpsewhich` finds
  `assets/nu-logo-black.pdf` and `chemicals.tex` exactly as it did at the old
  flat paths — no code change needed in `nulabreport.sty`). Updated every
  path reference this changed: `nulabreport.sty`'s manual comment,
  `install.sh`'s manual-location message, both `dependencies/*.sh` scripts,
  `dependencies/README.md`, `CLAUDE.md`'s file table and its `CHANGELOG.md`
  cross-references, and the manual's own file-listing section (§2.1),
  recompiled so the shipped PDF matches. Historical changelog entries below
  are left exactly as written — they describe the layout at the time, not
  today's.

## v1.9.1 — 2026-09-12

### Fixed

- **`chemicals.tex`'s DNPH entry broke every build that reached it, with an
  error pointing nowhere near the actual cause.** `name = 2,4-Dinitro\-phenyl\-hydrazine,`
  carried a literal, unbraced comma in "2,4-". `\DeclareChemical` parses its
  field list with `\setkeys{labchem}{...}` (xkeyval), which splits on any
  unprotected comma; every other multi-token field in the file is wrapped in
  `{}` for exactly this reason, but this one wasn't. The mis-split value's
  tail then walked into `\-` (discretionary hyphen, a control sequence, not
  a character), and xkeyval's key-lookup machinery hit it mid-`\csname`,
  surfacing as `! Missing \endcsname inserted.` at whatever unrelated line
  happened to close the group next — LR3_draft.md, e.g., reported the error
  on its own line 460, nowhere near dnph. Found by reconstructing the full
  standalone .tex pandoc hands to the engine (`pandoc ... -t latex
  --standalone --include-in-header preamble.tex ...`) and compiling that
  directly, which put the real failing line in front of lualatex's own
  error instead of pdfmd's truncated tail. Fixed: `name = {2,4-Dinitro\-phenyl\-hydrazine},`.
  **Any future compound name with a bare comma needs the same brace-wrap —
  this isn't specific to DNPH.**

### Notes

- **`preamble.tex`'s `\input{tex/chemicals}` trap recurred, verbatim, on
  LR3.** This is the exact failure mode already recorded under v1.8.1 for
  LR1-2 — a report-local `tex/chemicals.tex` that doesn't exist (LR3 had no
  `tex/` directory at all) rather than the shared master. The fix applied
  here was the one the v1.8.1 entry recommended but left undone: LR3's
  `preamble.tex` now reads `\input{chemicals}` (bare, no `tex/` prefix),
  which resolves through the package's own `TEXMFHOME` symlink
  (`kpsewhich chemicals.tex` confirms it finds the master) — no local copy,
  no fork possible. Every course preamble should use the bare form unless a
  report deliberately wants its own compound-library fork, which nothing in
  this project currently does.
- **Multi-argument raw-LaTeX macro calls (`\irspectrum`, `\irspectrumcompare`)
  written bare in a report's markdown silently truncate.** Pandoc's markdown
  reader recognizes an unknown `\command[opt]{arg}` as one raw-passthrough
  unit, but only up to the *first* mandatory brace group — everything after
  is read back as ordinary paragraph text, and the writer re-escapes those
  braces as literal `\{`/`\}` characters. For `\irspectrum`, which takes four
  mandatory groups, this ships three of them as visible garbage text and
  breaks the paragraph structure the `pgfplots` `axis` environment needs
  mid-figure — LaTeX fails with `Paragraph ended before
  \pgfplots@@environment@axis was complete`, again pointing at the wrong
  line. LR3_draft.md had all 8 of its `\irspectrum` calls written this way.
  Fixed by wrapping each call in a raw block:

  ````
  ```{=latex}
  \irspectrum
    [ymin=45]
    {ir_unknowns/plain/1_plain.csv}
    {Transmittance \%}
    {726.1/87.0, ...}
    {Infrared spectrum of unknown 1.}
  ```
  ````

  which pandoc's `raw_attribute` extension passes through completely
  untouched. `` `\label{tbl:id}`{=latex} `` (inline, backtick form) was
  already the documented pattern for a single short raw token — this is the
  same mechanism for a multi-line, multi-argument call. Neither
  `nulabreport-manual.tex` §15 nor any example shows the markdown-embedded
  form of `\irspectrum` (only the pure-`.tex` demo in `examples/`); worth
  adding to the manual before the next report needs it.

## v1.9.0 — 2026-09-09

### Added

- **`\labsetup{furniture=false}` and `\labsetup{captions=bare}`** — for a
  document that is not a lab report at all: a peer-share handout of raw IR
  spectra ("just pure latex ir spectra", the author's own spec, 2026-09-09).
  `furniture=false` exposes the switch the title page already used on
  itself (`\Lab@nofurniture`, sec. 5) as a public, documented key so a whole
  document can turn off the logo/footer overlay, not just one shipout; since
  the footer badge is the only place `\thepage` is ever drawn
  (`\pagestyle{empty}` has been in force since the eso-pic rewrite), that
  also makes every page unnumbered, for free.
  `captions=bare` makes `\irspectrum`/`\irspectrumcompare` (sec. 15) caption
  with no figure counter and no "Figure N." label — just the text given,
  e.g. "Unknown 1" — drawn as a small italic line pinned near the page's
  bottom edge (`\LabBareFooterGap`, same eso-pic overlay mechanism as the
  report's own footer, a second independent `\AddToShipoutPictureFG`
  registration) rather than typeset inline right after the plot. Revised
  mid-session from a first draft that put the caption inline, directly under
  the plot: built as an 8-page handout and reviewed by the author, that version
  read as unbalanced — the plot sat in the upper two-thirds of an otherwise
  empty landscape page, caption crowded against the x-axis label, a slab of
  dead space below both. Pinning the caption to the bottom instead lets the
  plot use a height close to the full `\textheight` (see the landscape-
  height pitfall below), with the caption sitting where a page-identifying
  label reads naturally, rather than competing with the plot for the same
  vertical space. Deliberately scoped to `\irspectrum`/`\irspectrumcompare`
  only; every other caption in the package (tables, the grid Chemicals
  table) is unaffected regardless of this switch.
- **`dependencies/spa_peaks.py`** — an OMNIC `.SPA` reader (the validated
  parser from `SPA_PROCESSING_INSTRUCTIONS.md`, copied verbatim, not
  re-derived) plus two peak-picking modes: `--mode manual` (you already have
  the wavenumbers; it finds each trough and a non-colliding `label_y`) and
  `--mode auto`, a genuine automated search parameterised the way
  Spectragryph's own peak-label dialog is (`--threshold`, `--prominence`,
  `--digits-x`/`--digits-y`, `--type`, `--angle`). Documented in the script's
  own docstring, plainly, as this script's own interpretation of those two
  dialog fields, not a verified reproduction of Spectragryph's closed-source
  internals — and that `--type` (x+y / x / y) only changes the script's own
  review printout, never the figure: `\Lab@irpeak` has only ever drawn the
  wavenumber, matching every real spectrum in this package's own corpus and
  standard organic-chemistry practice, so bare mode does not add intensity
  labels to the plot itself.

### Fixed / documented

- **`\global\renewcommand` does not actually persist past the end of a
  group, on this TeX Live — `\global\def`/`\gdef` do.** Found while wiring
  up the bottom-pinned bare caption above: `\irspectrum`'s figure content
  is boxed via `\bgroup`/`\egroup` under the hood (LaTeX's normal float-
  capture mechanism, still in effect for an `[H]` float), so storing the
  caption text for the page overlay to read later needed a genuinely global
  assignment. `\global\renewcommand{\Lab@barefootertext}{...}` looks like
  the documented, idiomatic way to do that, and produced no error — but the
  value was silently back to empty the instant `\end{figure}` closed the
  group, confirmed in isolation with a three-line test (`\global\def`,
  `\gdef`, and `\global\renewcommand` each setting the same macro inside a
  bare `{...}` group): the first two took effect past the group, the third
  did not. `\Lab@figcaption` now uses `\gdef` directly. Worth remembering
  for any future macro that needs to leave a value behind for
  `\AddToShipoutPictureFG` to read at shipout time.
- **A figure taller than a `landscape` page's own `\textheight` produces a
  silent extra blank page, not just an overfull box.** Found building the
  8-page IR-spectrum handout above: an early draft at `height=0.82\linewidth`
  on a 0.6in-margin, one-figure-per-page document rendered each spectrum
  onto its own page as expected, but doubled the page count to 16 — every
  real spectrum followed by a genuinely blank landscape page. Root cause:
  `landscape`'s `\textheight` is the *original portrait page's width* minus
  its margins (about 6.1in on this package's own A4/1in course geometry,
  regardless of how wide the landscape sheet is), and `\irspectrum`'s figure
  is a single atomic `[H]` box — ask for one taller than that and
  `\flushbottom`'s page-filling accounting ships the extra page rather than
  refusing outright. The existing landscape-IR-spectrum example in the
  manual (`height=0.62\linewidth`) already fits *because* that fraction was
  tuned to this package's own course margins, not because the fraction
  itself is safe in general — confirmed by reproducing the same overflow at
  0.82 and clearing it at an explicit `height=6.6in` (later `6.8in`, once
  the caption moved out of the plot's own flow — see above) for the wider
  margins/page used here. Documented in the manual (sec. 4.6) as a named
  pitfall: after writing any new `landscape` + `\irspectrum` figure, check
  the actual rebuilt page count against how many figures you wrote, and
  treat any mismatch as an `Overfull \vbox` first, not a content bug.

## v1.8.3 — 2026-09-09

### Fixed

- **Chemicals table: Solubility values colliding with Flammability, no gap.**
  The author's actual `pdfmd`+STIX build (not the sandbox's prior fallback font)
  showed several 3-4-digit water-solubility values — K2CO3's "110 g/100 mL",
  butanone's "22.3 g/100 mL", ethyl acetate's "8.3 g/100 mL" more mildly —
  running straight into the next column's first word ("non-flammable",
  "−9 °C flash point") with zero space between them. Root cause, measured
  rather than guessed: `chemicals.tex` writes each solubility as one
  unbreakable siunitx run (`{110\,\si{\gram}/100\,\si{\milli\litre}}`, no
  legal LaTeX break point inside it), and the `Q` columntype's `L{}` cells
  don't wrap or truncate an overlong run — they let it protrude straight
  into the neighbouring cell. pdfplumber's character boxes on the compiled
  PDF confirmed the exact overflow: "110 g/100 mL" ran 3.3 pt past the
  Solubility column's right rule, "22.3 g/100 mL" 5.7 pt past it, enough to
  overlap the very next cell's first glyph. Fixed by reallocating column
  width in the `Q` columntype (`nulabreport.sty`): Solubility widened
  0.108→0.128 of `\LabTblW`, Toxicity/Hazards narrowed 0.328→0.308 to keep
  the total at exactly 1. Verified on the rebuilt PDF: every solubility
  value, including all three that used to collide, now has proper spacing
  before Flammability.

- **Figure 1 and Figure 2 captions splitting "Figure N." onto its own line
  — root-caused, patch tried and reverted on the author's explicit call, not yet
  fixed in LR1-2 itself.** Root cause, confirmed with an isolated
  `pandoc -t latex` test rather than assumed: a markdown line consisting
  solely of a complete, balanced-brace macro call (`\LabCaptionBegin{figure}`
  alone on its own line, the pattern the macro's own doc comment used to
  show as correct) is parsed by pandoc's raw_tex extension as its own
  standalone `RawBlock`; the LaTeX writer then unconditionally inserts a
  blank line between distinct blocks, which compiles to a real `\par`,
  splitting "Figure N." from the caption text. Joining the caption's first
  words onto the same line as `\LabCaptionBegin{figure}` does remove that
  split — confirmed via `pandoc -t latex` and a rendered PDF — but doing so
  on LR1-2 also collapsed a different vertical gap the author reported as visibly
  inconsistent with the rest of the document once they saw it built (they asked
  for the join to be reverted rather than trading one inconsistency for
  another under deadline). The two gaps interact somewhere in the same
  `\par`/blank-line mechanics and haven't yet been disentangled — that's
  the open item, not the root cause, which stands as described above. The
  macro's doc comment has been corrected regardless (it demonstrated the
  broken two-line pattern), since the underlying pandoc trap is real even
  though LR1-2's specific fix was rolled back. Reverting also restored the
  page positions the author expected (ferric-chloride paragraph on page 3,
  Purpose on page 4, Calculations on page 8) — see the flushbottom-cascade
  note below, which this revert simply runs in reverse.

- **Both fixes above freed real vertical space, which reflowed the whole
  document forward by about a page — expected, not a regression.** Under
  `\flushbottom`, recovering the wasted blank-paragraph space from the
  caption bug (present since the figures were first written, not something
  this session introduced) let content that used to just barely spill onto
  the next page fit on the current one, and that saving cascades forward:
  measured on LR1-2, the ferric-chloride-test paragraph in the Introduction
  moved from page 3 to page 2, and the Calculations section heading from
  page 8 to page 7 — one full page earlier throughout the front half of the
  document. The total page count held at 23 (the same slack was simply
  reabsorbed later on), and, checked specifically because the v1.8.2 entry
  below already burned us once on trusting page count alone: the appendix
  layout that was so carefully tuned two entries ago — Figures 10/11/12
  (the three authentic-reference IR spectra) together on page 22, Figures
  13/14 (the peer spectra) on page 23 — is unchanged. Lesson: a
  `\flushbottom` document at a fixed page target will visibly reflow every
  time *any* upstream vertical space changes, even a fix that has nothing
  to do with pagination on its face; that is the mechanism working as
  designed, not instability. A local, hand-placed `\vspace` patch written
  to compensate for the old (buggy) spacing will double-compensate once
  the underlying bug is fixed at the package level, and should be removed
  rather than kept "just in case." **Update, same day:** the caption half
  of this cascade was reverted (see above) once the author saw the built result —
  the page numbers this bullet describes are what the caption fix alone
  produced, not LR1-2's current, reverted state. Only the column-width fix
  is still contributing to the cascade in the shipped document.

- **Open thread, flagged by the author, not designed here: object-to-object
  spacing (figures, tables, chemfig schemes, IR spectra, anything
  float-like) should probably be a single rule, not whatever each macro
  happens to do.** His proposal, worth trying next time there's room to
  do it properly rather than under deadline: a default gap when a
  float-like object borders prose on a given side, halved (or some other
  fraction) when it borders another float-like object on that side
  instead — so two adjacent figures (peer spectra 13/14, the actual
  complaint that prompted this) don't each carry a full prose-facing gap
  toward each other. Currently every macro that opens a caption or a
  float sets its own spacing ad hoc (`\LabCaptionEnd`'s
  `\vspace{0.3\baselineskip}`, `chembleed`, individual figure macros'
  `skip=2pt`/`belowskip=0pt` in `\captionsetup`, etc.) with no shared
  concept of "what's on the other side of this gap." Investigate whether
  a single length register plus a check of the previous/next block type
  can replace the per-macro constants before adding another one.

## v1.8.2 — 2026-09-09

### Added

- **In-document links, coloured.** `\cref`/`\Cref` (cleveref, already loaded)
  now has real `\label{}`s to jump to on every table and figure, not just the
  two equations that already used it. `hyperref`'s `linkcolor`/`citecolor`
  changed from `LabFooterBg` (black under the default `scheme=black`, so a
  functioning jump link looked identical to plain text) to `nuirred` — the
  same accent red already used for the IR-spectrum plot line — as the
  package's own default, not a per-report override. `urlcolor` is unchanged
  (`blue`). Verified on LR1-2 by extracting the compiled PDF's annotation
  dictionaries with pdfplumber: a `\cref{tbl:chemicals}` reference resolves
  to a real `/GoTo` link (`D: table.1`), and — this was worth checking
  explicitly, since it looked plausible but unconfirmed for several
  sessions — a `[@citation]` marker resolves to a real `/GoTo` link straight
  to its entry in the References list (`D: ref-<citekey>`); both render in
  the new accent colour (measured character fill colour `(0.6902, 0.22745,
  0.18039)`, i.e. `B03A2E`). `link-citations: true` in `metadata.yaml` and
  `colorlinks=true` here were already in place — this was a real, working
  feature that had simply never been colour-differentiated or verified.
  How to label a table built by nulabreport's own pandoc table filter
  (`nulabreport.lua`'s `Table()`): pandoc's `{#tbl:id}` caption-attribute
  syntax does **not** attach to the Table block in this pandoc version (a
  `pandoc -t native` round-trip showed the attribute staying in the caption
  as literal text, `Attr` empty) — instead put a raw-inline LaTeX span
  inside the markdown caption text itself: `` `\label{tbl:id}`{=latex} ``.
  `blocks_to_latex` (used by `Table()` to render the caption) passes a
  `RawInline` straight through, so this needs no Lua-filter change. A table
  built directly with `\chemicals{...}{caption}` just takes `\label{...}`
  typed into the caption argument like any ordinary LaTeX caption.

### Fixed

- **Chemicals table never actually cited PubChem.** All thirteen `pubchem-*`
  entries in `nulab.bib` were "stored, never printed" provenance records
  (`chemicals.tex`'s own `source` field points to them, but nothing in the
  document body ever wrote `[@pubchem-...]`) — so despite the numeric
  corrections two sessions ago being genuinely PubChem-verified, the
  compiled report cited nothing for the whole table. Fixed the way the
  older reports do it (see `chemicals_extracted.md`'s
  per-report reference lists, e.g. LR4/LR5/LR6): one combined entry,
  `pubchem-lr12`, naming all thirteen compounds with their CID in its own
  title text, cited once — `[@pubchem-lr12]` — in the sentence introducing
  the table, not inside `\chemicals{}{caption}`'s own argument. That
  argument is a LaTeX macro argument, which pandoc's citation processor
  never sees (this is documented already, under "Known limitations" —
  it just hadn't been connected to this specific request). The thirteen
  individual `pubchem-*` entries stay in `nulab.bib` as internal provenance
  only.

### Changed

- **Peer IR-spectra height (LR1-2 Figures 13/14) — and the upstream sentence
  that made the first attempt at this far worse than it needed to be.**
  Citing the new combined PubChem entry above added one six-line
  reference-list entry, which — on a document built with `\flushbottom` and
  already only ~6 pt of slack on its final page — pushed the report from 23
  to 24 pages. The first fix drafted the introductory sentence as two lines
  ("Physical and hazard data for the chemicals used (Table 1) are drawn
  from the PubChem compound records for each compound[3]") and tried to
  compensate purely by shrinking the two peer figures: bisecting
  `\irspectrum`'s `height=` key (package default `9.5cm`) against the
  rebuilt page count found `height=3.8cm` as the threshold — a much bigger
  cut than the new entry's own height would suggest, confirming
  `\flushbottom`'s glue only has a couple of points of stretch per heading
  to absorb a change before content reflows in whole-line jumps that
  cascade forward. But checking *only* the final page count missed a real
  regression this caused earlier in the same cascade: the two-line sentence
  pushed Figure 12 off page 22 entirely, breaking a layout of three
  authentic-reference spectra sitting together that page had had all
  along, and leaving Figure 12 stranded alone on page 23 above 13/14 — the author
  caught this by eye; page count alone would never have shown it. Cutting
  the intro sentence down to one line ("Physical and hazard data for the
  chemicals used[3]." — dropping the `(Table 1)` cross-reference and the
  redundant "compound records for each compound") removed enough upstream
  height that Figure 12 stayed on page 22 *and* the compensating cut needed
  on Figures 13/14 shrank to `height=8.1cm` each — barely more than the
  original naive guess, and a far smaller, more legible reduction than
  `3.8cm`. Re-bisected against both the rebuilt page count and against
  which page each of Figures 10/11/12 landed on, not page count alone;
  `height=8.1cm` is the largest value (0.1 cm steps) that keeps Figure 12
  on page 22 and the whole document at 23 pages, with page 23's bottom
  margin measured at the same ~6.4 pt as the original, unmodified page 23.
  Lesson for next time: when compensating a `\flushbottom` reflow, check
  every page the cascade could plausibly have touched, by eye or by which
  named figure/table landed where — not just the final page count, which
  can go back to the right number while an earlier page has quietly lost a
  figure it used to hold. `\label{tbl:chemicals}` (added above) is
  currently unreferenced by any `\cref` in the report body as a result of
  this trim; it still resolves fine for a future reference to Table 1, it
  just isn't pointed at from this particular sentence any more.

## v1.8.1 — 2026-09-09

### Fixed

- **Materials heading spacing (Glassware/Equipment/Consumables) — the v1.8.0
  fix was itself wrong.** That fix gave `\paragraph` a fixed but *non-zero*
  beforeskip (`0.75\baselineskip`) to stop `\flushbottom` stretching it
  unevenly. It removed the stretch, but reintroduced the exact complaint in
  a new shape: `\@startsection`'s `\addvspace` collapses two adjacent
  vertical skips to their *max* rather than summing them, so a `\paragraph`
  immediately after a `\section` ("Glassware", right after "II. MATERIALS")
  still showed near-zero gap, while a `\paragraph` after an ordinary body
  paragraph ("Equipment", "Consumables") showed the full 0.75-baselineskip
  gap — uneven again, just for a different reason, and still visible on
  LR1-2 p6 after the v1.8.0 sync. The author flagged this as the same unresolved
  issue a fifth time. The actual requirement was simpler than either fix:
  zero extra gap, always, regardless of what precedes the heading. Beforeskip
  is now `0pt`. Verified against a fresh render: all three items now sit
  with identical, uniform spacing at every transition (measured, not just
  read — pdfplumber before/after on LR1-2 p6).
- **Title page dates sat too high.** Measured against the same reference PDF
  used for the v1.8.0 layout work (pdfplumber, both PDFs on an A4/841.89pt
  page): the reference's "Submission Date" baseline sits 67.1pt from the
  page's bottom edge; LR1-2's sat 110.2pt from the bottom, 43.1pt too high.
  The trailing `\vspace` after the date lines (0.4in) is what the preceding
  `\vfill` steals its stretch from, so *widening* that reserve — tried
  first, on the reasoning that more reserved space would push the dates
  down — instead pushed them further up (confirmed empirically: setting it
  to 1.0in moved the measurement to 153.4pt, worse in the same direction,
  because `\vfill` sits above the dates and shrinks by whatever the reserve
  below grows by, moving the whole block earlier from the top to keep the
  page height constant). The reserve needed to *shrink*, past zero:
  `\vspace{-0.2in}`. Re-measured after the fix: 81.5pt (Performance Date)
  and 67.0pt (Submission Date) — matching the reference's 81.5pt and 67.1pt
  to within rendering tolerance.
- **Seven `chemicals.tex` values corrected against real PubChem data, and
  one flagged as unverifiable.** the author had downloaded the actual PUG-REST JSON
  record for every compound in this report by hand into
  `~/Downloads/pubchem/` (PubChem's robots.txt blocks Claude's own automated
  fetch tool, but not a manual browser download — a real workaround, not a
  "PubChem refuses automated requests" excuse, which is what `nulab.bib`
  incorrectly claimed before this fix). Cross-checking `chemicals.tex`
  against those files line by line found: acetaminophen's decomposition
  temperature (~387→>500, matching the source's actual "&gt;500" boiling
  point rather than an unsourced number); ethyl iodide's melting point
  (−111→−108); potassium carbonate's density (2.43→2.29 g/cm³, three
  citations agree); butanone's water solubility (27.5→22.3 g/100 mL); MTBE's
  water solubility (26→51 g/L); magnesium sulfate's water solubility
  (35→71 g/100 mL); and ferric chloride's melting/boiling figures tightened
  to the source's own values (306/315→304/316). Phenacetin's density
  (1.24 g/mL) was found to have **no PubChem-reported value behind it at
  all** — the downloaded record contains only a dead "search Springer
  Materials for density" link, no actual number — despite being cited to
  `pubchem-phenacetin`; left in place but flagged in both `chemicals.tex`
  and `nulab.bib` rather than silently re-cited, pending a real source.
  `nulab.bib`'s thirteen `pubchem-*` entries for this report now carry their
  actual verified CIDs in the title (previously omitted under a false claim
  that they "were not verified"), matching the house style already used for
  `pubchem-acetanilide` and the others added before this report.

- **NaOH, NaCl, and FeCl3 were labelled by working concentration
  ("(5% aq.)", "(sat. aq.)", "(0.1% aq.)") but tabulated with pure-solid
  physical constants.** A real 5% NaOH solution does not melt at 318°C or
  have a density of 2.13 g/mL; those are solid NaOH's values, correctly
  sourced but wrongly labelled. The author's call: drop the concentration
  qualifiers (plain "NaOH", "NaCl", "FeCl3") rather than research the
  dilute-solution-specific constants, since the working concentration is
  already stated in the Procedure prose where it matters.
- **`LR1-2/tex/chemicals.tex` had silently forked from the shared master
  copy in `~/dev/tex/nulabreport/chemicals.tex`.** `preamble.tex`'s
  `\input{tex/chemicals}` reads a report-local copy, not the package's own
  (the master's header comment "Loaded automatically if it sits beside your
  report; otherwise `\input` it" only covers the *automatic* case; LR1-2 is
  on the explicit-`\input` path). Every fix above was made in the master
  first and verified there, then this fork surfaced when Table 1 in the
  actual LR1-2 build still showed the old, wrong numbers after a rebuild --
  every single edit this session had been landing in a file the report
  never reads. Resolved for now by overwriting the local copy with the
  master's current content; the underlying two-copies-of-one-source-of-truth
  setup is still there and worth resolving properly (delete the local copy
  and rely on the automatic load, or symlink it) so this can't recur.

### Notes

- **A CID error found in unrelated backlog research, not this report:** the
  `chemicals_extracted.md` inventory (compiled for LR1–LR8 by an earlier
  session) lists CID 23005 as petroleum ether; the actual PubChem record at
  that CID is an unrelated drug-like molecule,
  2-[bis(2-hydroxyethyl)amino]-1-(4-chlorophenyl)-2-phenylethanone. Not
  fixed here — petroleum ether isn't used in LR1-2 — but worth catching
  before that CID is ever cited in a future report.

---

## v1.8.0 — 2026-09-09

### Added

- **`\labsetup{titlepagenumbering=true|false}`.** Whether the `titlepage`
  layout's body counts the title page in its pagination — `true` (the
  existing, unchanged default) prints "2" on the body's first physical page;
  `false` runs `\setcounter{page}{1}` right after the title page instead, so
  the body starts at "1". Runtime rather than a class option, since which
  reads clearer is a matter of house taste, not something fixed per course.
  Raised on LR1-2: the current behaviour is self-consistent (page "2" is
  genuinely PDF page 2) but the author asked whether starting at "2" might read as
  confusing to a grader; this makes it a one-line choice instead of a
  judgment call baked into the package. LR1-2 itself still uses the default
  (`true`) — nothing was switched without being asked.
- **Two independent title-page date fields.** `\LabPerformed` already existed
  as a package macro but had no title-page call site wired up to it; pdfmd's
  `DOCUMENT_LATEX_KEYS` already maps a document's `performed:` front-matter
  key to `\renewcommand{\LabPerformed}{...}`, so no pdfmd change was needed
  either — only `\LabTitlePage` itself was missing the second line. The title
  page's date block now prints "Performance Date: <performed>" above
  "Submission Date: <date>" (each line only appears when its field is set),
  instead of a single "Submission Date" that was, in practice, always
  `\today`. A report that wants both simply sets `performed:` in its front
  matter alongside the usual `date: "\today"`.

### Fixed

- **Chemicals table's bleed silently widened footers on the same physical
  page.** `chemicalstable` used to do
  `\addtolength{\textwidth}{2\LabChemBleed}` to widen itself into the
  margins, then restore `\textwidth` afterwards. `\AddToShipoutPictureFG`
  (eso-pic) draws the header/footer at `\shipout` time, which runs from
  TeX's output routine — decoupled from the input processor's
  `\begingroup`/`\endgroup` grouping that the temporary widen/restore relied
  on. TeX buffers pages ahead of where it currently ships out, so a
  `\textwidth` mutation that was correctly scoped for the *input processor's*
  later typesetting could still be in effect when a *different, already
  laid-out* page was actually shipped — on LR1-2 this made page 6's footer
  strapline wrap after the wrong word ("...Organic Chemistry Laboratory" /
  "Report" instead of "...Organic Chemistry" / "Laboratory Report"), on a
  page that has nothing to do with the Chemicals table at all. Root cause
  confirmed by checking that the wrap changed depending on unrelated content
  earlier in the document, which only makes sense if some global state was
  leaking. Fixed by never touching the real `\textwidth` register: a new
  `\LabTblSetWFrom{width}{ncols}` takes the width to compute columns against
  as an explicit argument, and `chemicalstable` calls it with
  `\textwidth+2\LabChemBleed` directly (`\LTleft`/`\LTright` handle the
  actual bleed into the margins). `\LabTblSetW{ncols}` — the old entry point,
  used nowhere else that mutates `\textwidth` — is now defined in terms of
  the new helper, unchanged for every existing caller.
- **Materials heading spacing (Glassware/Equipment/Consumables) was uneven,
  not just tight.** Measured on LR1-2 p6: "Glassware:" sat 2.5 pt below
  "II. MATERIALS", while "Equipment:" and "Consumables:" sat 21-33 pt below
  their preceding paragraphs — inconsistent, not merely small. Root cause:
  `\paragraph`'s `article`-class default beforeskip, `3.25ex plus 1ex minus
  .2ex`, is stretchy glue, and `\flushbottom` (added in v1.7.1) stretches
  whatever stretchy glue exists on a page to fill `\textheight` exactly — on
  a page this sparse, that meant the three headings absorbed very different
  amounts of stretch. Fixed with a `titlesec` `\titleformat`/`\titlespacing`
  pair giving `\paragraph` a fixed, non-stretchy space above
  (`0.75\baselineskip`, no plus/minus) — `[runin]` shape, so the existing
  "Glassware:    <content>" run-in convention is unaffected (confirmed
  `\subsubsection`'s `[block]` shape would have broken that convention,
  and was not used).

### Notes

- **Figure 2's caption spilling to the next page (LR1-2) turned out to
  already be fixed** by the two fixes above, once both were in place — the
  `\small`-flowchart-text change the author suggested as the fix was tried and found
  unnecessary once the actual causes (chembleed leak, paragraph spacing) were
  removed; the flowchart keeps its original text size.
- **`\irspectrum` peak-label placement, documented for future adjustment.**
  Figure 4 (LR1-2, crude product IR) had fingerprint-region labels sitting
  visibly far from the curve compared to Figure 3, traced to the label's
  fixed 3-unit leader tick not reaching that far — the fix was to measure
  each peak's actual CSV trough value in a ±15 cm⁻¹ window (a short Python
  script over the same CSV `\irspectrum` reads) and set `label_y` to roughly
  `trough − 5` to `trough − 8`, not to guess a value and eyeball the render.
  This recipe is now written into the peak-label documentation comment above
  `\irspectrum` in `nulabreport.sty` §15, so a future session reaches for a
  measurement instead of rediscovering it.

---

## v1.7.3 — 2026-09-08

### Fixed

- **Booktabs table captions ("captioning air") — the real fix.** the author flagged
  Table 2's caption on LR1-2 as reading like "captioning air": floating free
  above its table instead of labelling it. Two things were wrong, found in
  sequence:
  1. `\LabCaptionBegin`/`\LabCaptionEnd` were written for a caption BELOW its
     float (every figure, and the grid Chemicals table) — no gap before, a
     gap after. A caption ABOVE a table needs the mirror image, and using the
     same macros put the gap on the wrong side.
  2. Even fixed on the right side, a caption typeset as its own paragraph
     ahead of `\begin{labtabularbt}` has nothing tying it to the table that
     follows — on a page that ran out of room right there, TeX could (and on
     LR1-2 p8, did) break the page *between* the caption and its table,
     stranding the caption alone at the foot of one page while the whole
     table started fresh on the next. A `\needspace` patch aimed at that
     second problem then caused a worse one on a different, longer table
     (Table 3): it has no notion that a table might legitimately need to
     break a few rows in rather than staying together as one atomic unit, so
     it forced a table that fit fine to jump a page anyway, and in the
     process momentarily produced a page with a duplicated header row and the
     caption sandwiched in the wrong place.

  The actual fix drops both hand-rolled approaches: the caption is now a
  real `\caption{...}` — the same one the figure macros already use, styled
  by the `\captionsetup` in §7 — placed as the table's own first row, inside
  `\begin{labtabularbt}...\end{labtabularbt}`, ahead of the header. longtable
  already has a page-break test that treats everything up to `\endfirsthead`
  as one inseparable unit (the same logic that already keeps a continuing
  table's repeated header glued to its next row); putting the caption inside
  that unit means longtable's own tested algorithm keeps a table's caption
  with its table for free, with no custom spacing math to get wrong.
  `nulabreport.lua`'s `Table()` now bakes the caption into the raw LaTeX
  block instead of leaving it as a separate document-tree paragraph;
  citeproc already resolves `[@citation]`s before this filter runs (it's
  positioned via `--citeproc` before `--lua-filter` on the pdfmd/smoke-test
  command line), so nothing is lost. `labtabularbt`'s old
  `\addtocounter{table}{-1}` — needed by the *other* grid-table macro's
  `\captionof`, which double-steps the counter — over-corrected once a real
  `\caption` was doing the (single) stepping itself and was removed; every
  table now numbers sequentially again (verified against a 4-table document:
  Table 1 Chemicals, 2, 3, 4, all correct, where the intermediate design
  above briefly mis-numbered every booktabs table "Table 2").
  `\LabCaptionBegin`/`\LabCaptionEnd` themselves are completely untouched —
  every caption-below use (figures, Chemicals table) is unaffected.
  Verified against LR1-2's actual Table 2 (short, previously orphaned — now
  moves as a whole to the page with room, caption snug above it) and Table 3
  (long, breaks across two pages — now starts wherever it actually fits,
  with a clean single repeated header on the continuation page, no wasted
  blank page and no duplicate-header artefact), plus the full smoke test.

---

## v1.7.1 — 2026-09-08

### Fixed

- **`\flushbottom` instead of article's default `\raggedbottom`.** A footnote
  is typeset as a TeX insertion immediately after the last body line that fit
  on the page — not anchored to the page's bottom edge — so under
  `\raggedbottom`, a page that happened to end a little short (a paragraph
  followed by a section break, say) left the footnote sitting hard against
  the body text with a slab of dead air below it before the footer overlay,
  instead of at the foot of the page where the name suggests it belongs.
  Flagged by the author on LR1-2 p3: the gap should open up *before* the footnote,
  not after. `\flushbottom` makes every page stretch its interline glue to
  fill `\textheight` exactly, so the last body line — and the footnote riding
  behind it — lands snug above `\LabFootBottom`. Verified against the full
  smoke test (all three engines agree on pagination, landscape pages still
  genuinely wide) and a full visual pass of LR1-2's 20 pages; no artefacts
  found. Reflows page count for any existing report — LR1-2 dropped from 23
  pages to 20 purely from this change, before any content was touched.
- `dependencies/smoke-test.sh`'s footer-position assertion was still checking
  against the original `0.6833 in` .dotx measurement; it now checks `0.49 in`,
  matching the deliberate `\LabFootBottom` reset recorded in `nulabreport.sty`
  §2 and the v1.7.0 entry below. The test was failing on a since-intentional
  value, not a regression — a stale assertion, not a stale build.

---

## v1.7.0 — 2026-09-08

### Added

- **Booktabs tables for ordinary markdown, alongside the ruled grid.** Every
  markdown table the Lua filter converts (`nulabreport.lua`'s `Table()`) now
  renders as booktabs — `\toprule`/`\midrule`/`\bottomrule`, no vertical
  rules, bold header, caption ABOVE — via a new `labtabularbt` environment.
  The Materials/Chemicals table is untouched: it never went through this
  filter (it's built by `\chemicals{}`/`chemicalstable` directly) and keeps
  the full ruled grid with the caption below, exactly as before. This was a
  side-by-side decision, not a guess: the same real Chemicals table and the
  same real RF (retention-factor) table from LR1-2 were rendered fully
  gridded and booktabs, caption below and above, and shown to the author. Verdict —
  Chemicals stays gridded/below (a short reference lookup, and it's what the
  reference Word corpus itself uses); the RF table and the IR-assignment table
  (both dense data, not lookups) move to booktabs/above. The old ruled-grid
  environment (`labtabular`, caption via `\LabCaptionBegin` below the table)
  is untouched and still there for a future table that wants it by hand —
  nothing was removed, the filter just no longer reaches for it by default.

### Fixed

- **`\prelab{N}`/`\inlab{N}` could break mid-tag** (`[pre-\nlab 4]`) because
  "pre-lab" has a breakable hyphen and the following space is an ordinary
  breakpoint. Both macros now wrap their output in `\mbox`, matching how
  every other short bracketed tag in the corpus reads as one unbroken unit.
  Reported by the author, LR1-2.

### Notes

- **The italic caption / bold `[pre-lab N]` tag "not applying" was a sandbox
  font gap, not a package bug.** `dependencies/fonts/` had shipped with only
  `STIXTwoText-Regular`; xelatex silently substituted Regular for every bold
  and italic request (`Font shape .../b/n undefined`, `/m/it`, `/b/it` — all
  three), which is why `\LabCaptionBegin`'s `\itshape` and `\textbf{[in-lab
  N]}` rendered upright in every sandbox screenshot this session, including
  ones that looked fine on inspection because nothing was cross-checked
  against the xelatex log. `\LabCaptionBegin`/`\LabCaptionEnd` and
  `\prelab`/`\inlab` were never at fault. Fixed by installing the full
  Regular/Bold/Italic/BoldItalic family (`dependencies/fonts/`, the author's own
  copy) — not a `.sty` change.

---

## v1.6.0 — 2026-09-08

### Added

- **`\Rf`** — the retention factor symbol (italic *R*, roman subscript f),
  written by hand dozens of times per TLC-heavy report until now. Matches the
  existing p-family (`\p`, `\pH`, `\pOH`, `\pKa`, `\pKb`, from chemmacros).

### Fixed

- **Chemicals table: merged m.p./b.p. cell never wrapped.** A compound
  declared with `mpbp` (decomposes rather than boils cleanly) rendered its
  merged cell as `\multicolumn{2}{c|}{...}` — plain `c` has no fixed width, so
  a long `(dec.)` annotation forced the whole two-column span, and the table
  around it, wider to fit on one line rather than wrapping. Now a fixed-width
  centred paragraph column, sized to the same combined width the mp+bp
  columns already measure at (0.066 + 0.078 = 0.144 of the table width, plus
  the `\tabcolsep`/rule the merge removes), so an `\newline` inside an `mpbp`
  value drops the annotation onto its own line instead. Note `\newline`, not
  `\\`: inside a `\multicolumn{n}{p{...}}{...}` cell, `\\` is never rebound to
  mean "line break" the way it is for an ordinary p-column in the table's own
  preamble — confirmed by an isolated test where even
  `\multicolumn{2}{>{\centering\arraybackslash}p{3cm}|}{a\\b}` raises
  "Missing \endgroup inserted" and drops the whole document. `\newline` is the
  primitive-level break and is unaffected. Reported by the author, LR1-2.
- **Footer sat visibly higher than the header sits low**, and on a page with a
  long footnote the two could collide (LR1-2 p13). `\LabFootBottom` (distance
  from the page's bottom edge to the bottom of the footer block) is now tied
  to `\LabHeaderTop` instead of the literal 0.6833 in taken from the Word
  template. This is a deliberate visual-balance choice at the author's explicit
  request, not a re-measurement of the .dotx — the original 0.6833 in
  provenance is kept in the comment. Trades a slightly wider
  x-margin-vs-y-margin asymmetry for a page that reads as vertically centred
  and leaves the footnote area real clearance.
- **Footnotes had no house style** and fell back to plain LaTeX `article`
  defaults — a full-`\textwidth` rule and 10 pt/12 pt spacing visibly
  different from the rest of the package, which on a page with a long note
  could run right up against the footer overlay (LR1-2 p13, same page as
  above). Footnote rule shortened to match the house rule weight (the corpus's
  own reference reports use a short rule, not the article-default full-width
  one); footnote text set in footnotesize with a hanging indent under the
  mark, consistent with every other small-text element in the package
  (captions, chemical tables).

---

## v1.5.0 — 2026-09-05

### Added

- **`\irspectrum` and `\irspectrumcompare`** — native pgfplots figures for IR
  spectra, reading the plain CSV produced by the `.SPA` parser
  (`SPA_PROCESSING_INSTRUCTIONS.md`) directly, so the same file is both what a
  future session reads to identify a peak and what the figure plots — one
  source of truth instead of a separate matplotlib rendering step.
  `\irspectrum` draws one spectrum with peak labels sitting BELOW the trough
  (OMNIC/Spectragryph convention), rotated, with a short leader tick.
  `\irspectrumcompare` stacks two spectra in independent-y-scale panels
  (a groupplots column) rather than overlaying them, because a weak trace
  overlaid against a strong one on a shared axis reads as noise. Both work
  unchanged inside `landscape` for a full-magnification figure — see manual
  sec. 4.6. Resolves the pgfplots-vs-R/tikzDevice question that had only ever
  been settled in chat: pgfplots reads CSV directly, no external plotting
  dependency needed.
- The CSV pair's PLAIN file (dot-decimal, `wavenumber,intensity`) is now
  clipped to ≥650 cm⁻¹ **at write time** by the parsing script, not only in
  whatever consumes it afterwards — the iS5's detector noise below that never
  reaches a plotting step at all. The ARCHIVAL file (semicolon, decimal comma,
  Spectragryph-mirroring) is untouched, full range, exactly as exported.

### Fixed

- A real pgfplots bug, reproduced in isolation, not hypothetical: neither
  plain `\foreach` nor `\pgfplotsforeachungrouped` can be used to loop
  drawing commands (labels, leader ticks) inside an `axis` environment.
  `\foreach` throws "Missing \endgroup inserted" past the first iteration
  (it opens a TeX group per loop body, which collides with the axis's own
  group bookkeeping); `\pgfplotsforeachungrouped` throws no error and runs
  every iteration's body (confirmed with `\typeout`), but its own "ungrouped"
  replay mechanism silently discards every draw except the last one's — only
  the final peak in a list ever reached the page. `\irspectrum`'s peak-list
  loop is a hand-rolled, purely-recursive delimited-argument macro instead:
  no groups, no replay queue, nothing for the axis to choke on.

### Notes

- pgfplots' automatic y-range (`enlarge y limits`) is computed too late to
  cover peak labels placed below the data minimum — pass an explicit `ymin`
  once a spectrum's peaks are labelled (documented at the top of sec. 15 in
  `nulabreport.sty`).

---

---

## v1.4.0 — 2026-09-05

### Added

- **A second front-matter layout.** `\usepackage[titlepage]{nulabreport}` opens
  with a separate title page — university, school, logo, course, report number,
  title, students, instructors and both dates — instead of the Word form's
  inline title block. Header and footer are suppressed on that page. Everything
  from page two onward is identical between the two. `form` stays the default.
  Proportions taken from a submitted CHEM212L report.
- Optional title-page fields, all of which vanish when unset: `course`,
  `section`, `instructor` (comma separated, one name per line), `performed`.
  pdfmd translates them from the front matter alongside `experiment`/`group`.
  `\role{...}` sets a parenthetical after a name.
- `\labsetup{secnumbers=roman|arabic|none}`. Roman stays the default; Arabic is
  just as common among students.
- The 28 unit shortcuts from the NU CHEM101L class — `\gmol`, `\kjmol`,
  `\moldm`, `\jgk` and the rest. Each expands to exactly the siunitx spelling
  it replaces, so output is unchanged and only typing is saved.

### Changed

- **The manual is now written for a general reader.** Personal paths, course
  folders, open decisions and the guidance for AI sessions have moved out of it
  into `LOCAL-NOTES.md`, which together with `CLAUDE.md` can simply be deleted
  before sharing the folder. Nothing else in the package refers to either.
- The smoke test additionally builds both layouts and both numbering styles.

### Fixed

- `\LabIfSet` no longer uses `\edef`: `\@title` may contain `\\` and
  `\@author` may contain `\and`, both of which expand recursively and exhaust
  the input stack. It uses expl3's blank test, which expands its argument once.
- `\NewDocumentCommand` arguments are short unless declared `+m`; the branches
  here contain `\par`.

---

## v1.3.0 — 2026-09-05

### Changed

- **Colour is now chosen as a scheme, not one setting at a time.** The
  department accepts three logo variants and each pairs with its own footer
  badge; the measured maroon belongs with the brown Word logo and clashes with
  the gold one. `\labsetup{scheme=...}` sets logo, badge and link colour
  together:

  | scheme | logo | badge |
  |---|---|---|
  | `black` (default) | black vector | black, white number |
  | `gold` | official gold/olive vector | olive `#58574B`, white number |
  | `word` | the .dotx's brown raster | maroon `#943734`, white number |

- Default is now `black`: it is the variant the other NU LaTeX template also
  defaults to, it prints cleanly, and it avoids pairing a gold logo with a
  maroon badge.
- Hyperlink colours follow the scheme instead of always being maroon.

### Added

- `\labsetup{footerbg=...}` and `\labsetup{footertext=...}`. `footerbg` takes
  either a hex triplet (`E0B154`) or a defined colour name (`nugold`,
  `nuolive`, `numaroon`).
- `nu-logo-black.pdf` and `nu-logo-gold.pdf`, both vector and trimmed to their
  ink. `nu-logo.png` stays, being what eight submitted reports used.
  The brown-vector and maroon-vector experiments from v1.2.0 are dropped — they
  are not variants anyone uses.

### Fixed

- A stray `\makeatother` inside the package switched `@` off for every
  `\define@key` after it. A `.sty` is already read with `@` as a letter, so the
  pair should never have been there.
- The smoke test found the page badge by its colour, which broke the moment the
  default scheme stopped being maroon. It now finds it by shape — the badge is
  the only solid filled block in the footer band — and additionally checks that
  the logo lands on the reference footprint whichever variant is selected.
  Verified: all three schemes render the logo at x 1.0000-2.6400 in,
  y 0.4900-0.8633 in, identical to the original raster.

---

## v1.2.0 — 2026-09-05

Harvested from two outside sources: a public NU lab-report LaTeX template
(`github.com/.../lab-report-template`, a CHEM101L class by another NU student)
and a well-formatted CHEM212L report by Ansar Seitkali.

### Changed

- **The logo is now vector.** `nu-logo.pdf` replaces `nu-logo.png`. The raster
  was a scrape — the .dotx's own alt-text points at an image-host URL — and its
  colours had drifted from the official `#E0B154` gold and `#58574B` olive to
  `#795642` and `#4B483F`, darkened by recompression, the shield severely. The
  vector is trimmed to its ink bounding box, so `height=\LabLogoH` reproduces
  the raster's printed footprint exactly: measured x 1.0000–2.6400 in,
  y 0.4900–0.8633 in against the reference 1.0000–2.6400 / 0.4900–0.8633.
- `assets/nu_logo.png` beside a report no longer overrides the logo
  automatically; use `\labsetup{logo=...}` to choose one deliberately.

### Added

- `\labsetup{logo=...}` — `nu-logo-legacy` keeps the old brown shield in
  vector form, `nu-logo.png` falls back to the raster.
- `nu-logo-legacy.pdf`, the same vector with the shield recoloured to the
  raster's `#795642`, for visual continuity with reports already submitted.
- Units siunitx lacks: `\molar`, `\atm`, `\torr`.
- `\xoverline{x}` — an overline scaled to the symbol, for sample means.

### Confirmed, not changed

- The footer strapline is a shared NU convention, not something specific to one
  course: the CHEM101L class independently uses
  `Department of Chemistry, School of Sciences and Humanities | <course>` with
  the same `|` separator and the same two-cell band. Its author defaulted the
  badge to black with white text, having no measurement for the maroon; ours
  keeps the measured `#943734`.

---

## v1.1.0 — 2026-09-02

### Changed — appearance

- **Maths face paired with the body text.** pandoc's template loads
  `unicode-math` for lualatex and xelatex and leaves equations in Latin Modern
  Math unless a `mathfont:` is given, which puts Computer Modern letterforms in
  the middle of STIX Two Text prose. The package now sets STIX Two Math — the
  companion face of the same family — at `\AtEndPreamble`.

### Added

- `\labsetup{mathfont=...}`, with `none` to leave maths untouched.

### Notes

- Guarded twice: `\setmathfont` does not exist under pdflatex, and
  `\IfFontExistsTF` keeps a missing font from being fatal. Verified: a bogus
  font name still produces a PDF, with a warning in the log.

---

## v1.0.0 — 2026-09-02

First packaged release. Everything below previously lived in a loose
`preamble.tex` copied from folder to folder.

### Added

- Packaged as `nulabreport` with course options `orgchem`, `genchem`, `qca`,
  `biochem`. A course folder now needs only a two-line `preamble.tex` and a
  copy of `metadata.yaml`.
- `nulabreport.lua`: ordinary markdown tables render in house style — fully
  ruled grid, bold repeating header, centred italic caption — with citations
  working inside the caption.
- Compound library: `\DeclareChemical` once in `chemicals.tex`, then
  `\chemicals{acetanilide, water}{caption}` in a report. Fields `name`, `mm`,
  `mp`, `bp`, `mpbp` (merged cell for decomposers), `density`, `solubility`,
  `flammability`, `hazards`, `source`.
- `nulab.bib`: one shared bibliography across every report and course, with a
  `pubchem-*` key per compound so data and provenance stay together.
- `labtable`, `labtabular`, `sidetable`, `sidefigure`, `sidebyside`.
- `\sample` and `\physical` for courses whose form is issued per report.
- `\labsetup{...}` for the handful of settings meant to be overridden:
  `kicker`, `separator`, `pagenumcolour`, `logoheight`, `badgewidth`,
  `footerbottom`, `chembleed`.
- Title block driven by pandoc metadata (`title`, `author`, `date`) plus
  `experiment` and `group`, which pdfmd translates.
- This manual, with a provenance table listing every measurement and its source.

### Changed — appearance

- **Headings** corrected to 12 pt, the same size as body text, from the Word
  `LRH1`/`LRH2`/`LRH3` styles. Second-level headings are block-level with an
  automatic colon, not run-in.
- **Title block** rebuilt from the Word table's six-column grid: value columns
  align across rows (the name's first letter sits above the experiment digit),
  the date value is flush on the right margin, and the experiment title is
  roman rather than italic.
- **Footer** rebuilt from measurements: two-line right-justified strapline, a
  badge whose height follows the line count (0.300 in at one line, 0.493 in at
  two), the whole block anchored 0.6833 in above the page edge and growing
  upward. Page number white.
- **All tables ruled**, matching the corpus — LR1's results table is a full
  Word grid just as its chemicals table is.
- **Chemicals column widths** rebalanced away from the numeric columns towards
  Toxicity/Hazards (0.216 → 0.328 of the block), so a typical row is two lines
  rather than four.
- **Markdown pipe tables** are sized to their contents and centred rather than
  stretched across the text block; grid tables keep their proportions.
- **Equation and reaction numbers** set bold; `chemfig` angle increment set to
  30°, so `[3]` is straight up.
- **Captions** centred, italic, 10 pt, below the float — style `LRCaption`.
- **QCA strapline** sits on its own footer line with no separator instead of
  being split mid-phrase.

### Fixed

- Header and footer drawn with `eso-pic` instead of `fancyhdr`, which latched
  its `\headwidth` on the first page, dropped its footer entirely on a
  landscape page, and left the page after one with a stranded footer.
- True landscape pages by swapping the physical page registers, replacing
  `pdflscape`, whose rotation turned the logo and footer sideways. `\hsize`,
  `\vsize` and `\columnwidth` are reset alongside `\textwidth`, without which a
  figure on the wide page silently kept the portrait width.
- References moved to pandoc's citation processor with an APA-7
  superscript-bracket style, reading BibTeX or inline YAML. The spurious blank
  line pandoc leaves between reference entries is removed.
- `\chemical` makes its field assignments globally: it is expanded at the start
  of an alignment cell, and a local assignment is undone by the first `&`.
- Rows are collected into a token list before the table is opened; running the
  list mapper inside the alignment left an extra empty row.

### pdfmd changes made alongside this release

Backed up as `pdfmd.py.bak-20260902`.

- A document's own `header-includes` is extracted and re-appended after the
  preambles. pandoc's `--include-in-header` *replaces* a metadata
  `header-includes` rather than adding to it, so any per-report preamble
  addition was previously discarded whenever a `preamble.tex` existed.
- Front-matter keys `experiment:` and `group:` become `\renewcommand` lines for
  the LaTeX side.
- Lua filters are auto-discovered beside the document or its metadata, but only
  under two names — `<document>.lua` and `nulabreport.lua` — so an unrelated
  `.lua` file can never silently change a render. They are passed after
  `--citeproc` so citations are resolved before the filter reads them.

---

## Known limitations

- A citation written inside a `\chemicals{...}{caption}` caption is not
  processed: the caption is a LaTeX macro argument, which pandoc's citation
  processor never sees. Cite the source in the sentence introducing the table.
  Markdown table captions do not have this restriction.
- Row spans in markdown tables are passed through as ordinary cells. Use
  `labtable` with `\multirow` when you need them.
- `sidetable` is `wrapfig` underneath, so it will not sit correctly if started
  in the last few lines of a page.
