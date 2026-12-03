# chemfig reaction-mechanism diagrams: a debugging guide

Written after a long back-and-forth fixing a two-panel mass-spec fragmentation
scheme (dashed pericyclic TS rings + curly arrows) in chemfig/TikZ. Every
item below is a bug that actually occurred, not a hypothetical. Read this
*before* touching a chemfig mechanism diagram — most of the "cursed" visual
results below took multiple render-inspect cycles to run down, and every one
of them is preventable if you check for it up front instead of eyeballing
the output and guessing.

> **Revision 2** (phenacetin-nitration σ-complex schemes, chemfig 1.71 / 2025-10-30).
> §0, §5 and §7 got short additions; §9–§15 are new; the checklist became §16
> (it is §20 since revision 3).
> Everything added was observed in a real compile/render, not assumed.

> **Revision 3** (Lab 8 phencyclone + norbornadiene schemes: a bridged polycycle
> drawn from 3D coordinates, chemfig 1.71, lualatex and pdfmd, 2026-10-26).
> §16–§19 are new; the checklist is now §20 and has new items at its end.
> Same rule as before: every item was seen in a real compile or render.

## 0. Setup

- `pdflatex` + `chemfig.sty` are commonly already present. `simplekv.tex`
  (a chemfig dependency) is sometimes missing from a minimal TeX Live
  install. Check with `kpsewhich simplekv.tex` before assuming you need to
  reinstall anything. If it's missing and the user can provide it, TeX Live
  checks the current working directory before the system tree — just drop
  the file next to your `.tex` and compile, no path configuration needed.
- **Always run `pdflatex` twice** (three times if you add a `\label`-like
  reference and still see the "Label(s) may have changed" warning after two
  passes). chemfig's named atom coordinates (`@{name}`) resolve through the
  `.aux` file exactly like `\ref` — a single pass places `\chemmove` overlays
  using stale/default coordinates. This produces genuinely broken-looking
  output (misplaced arrows, vanished dashes) that has nothing to do with
  your geometry and everything to do with needing a second pass.
- **Copy `chemfig.tex` next to `chemfig.sty`, not just the `.sty`.** The `.sty`
  only does `\input chemfig.tex`, so a bundled `.sty` paired with a different
  system `chemfig.tex` gives mismatched macros. Config macro names also change
  between versions: in v1.71 there is no `\setatomsep`; use
  `\setchemfig{atom sep=2em}` (same for `compound sep`, `arrow offset`,
  `arrow coeff`). The version is in `\CFver` / `\CFdate` at the top of
  `chemfig.tex`. A first compile full of "Undefined control sequence" on a
  config macro usually means this, not a typo.
- After every compile, `grep -i "error\|warning\|overfull"` the log. Don't
  just check the exit code — overfull hboxes and label warnings are silent
  otherwise and both produce visibly wrong output.

## 1. Debug in isolation, not in the full document

The single biggest time-saver: when you're not sure how a piece of chemfig
syntax will render (a `\charge` placement, a bond angle, an arrow bend),
**write a 5-line standalone test file** instead of iterating on the full
multi-panel scheme:

```latex
\documentclass[border=5pt]{standalone}
\usepackage{chemfig}
\begin{document}
\chemfig{PhX-[:30]\charge{100:8pt=$\scriptstyle\bullet\!+$}{N}(-[:160,0.75]H)-[:-60]C}
\end{document}
```

This compiles in under a second, isolates the one thing you're testing from
every other atom/label/color in the real molecule, and lets you resolve the
exact syntax before touching the real file. This is how the `\charge`
angle-collision bug (§4) and the arrow bend-direction bug (§3) below were
actually found — not by staring at the full rendered page.

## 2. Inspect at high DPI, and compare crops fairly

- `pdftoppm -r 400 ...` for a full-page overview; `-r 1200` with an explicit
  `-x -y -W -H` crop window when you need to see whether a line is actually
  dashed, whether two labels overlap, or whether an arrowhead lands where
  you think it does. Low-res full-page renders hide exactly the problems
  you're trying to diagnose.
- **When comparing two structures for relative size** ("is ring A smaller
  than ring B?"), crop both with the *same window size at the same DPI* from
  the *same full-resolution render*. Eyeballed crop windows of different
  implicit scale will make identically-sized structures look different and
  send you chasing a geometry bug that doesn't exist. (This happened —
  wasted a full round-trip before re-cropping both rings at equal scale and
  finding they were already the same size.)

## 3. Bond angles are absolute — use them to reason about geometry *before* rendering

`-[:angle,factor]`: `angle` is in degrees, 0°=east, counterclockwise
positive, measured in the **page frame**, not relative to the previous bond.
`factor` multiplies the default bond length (`atom sep`). This is in the
manual — check it instead of assuming.

Because angles are absolute, you can (and should) compute a ring's actual
vertex coordinates by hand or with a two-line script before rendering,
instead of discovering the shape is folded/concave after the fact:

```python
import math
def step(p, angle_deg, length=1.0):
    a = math.radians(angle_deg)
    return (p[0] + length*math.cos(a), p[1] + length*math.sin(a))
```

Chain the bond angles through this and look at the resulting points. A ring
meant to be a convex "kite" (as most 4-membered pericyclic TS drawings are)
should have its vertices roughly symmetric around a centroid. If one
diagonal is much shorter than the other, or the turn direction flips sign
partway around, the ring is concave/folded and will render as a tangle no
matter how the arrows are drawn — **fix the angles first**, don't try to
compensate with arrow tweaks.

Concretely: if you have two structurally-analogous rings (e.g. two panels of
the same mechanism type with different heteroatoms), give them the *same*
angle scheme. A ring built as `-60°, +60°, +120°(×0.95)` and a "matching"
ring built as `+30°, −30°, +120°(×0.95)` are NOT the same shape even though
the closing-bond angle matches — the closing angle has to be tuned to the
specific zigzag that precedes it. Copying only part of a working angle
scheme is how the second ring ended up folded.

## 4. Don't dash a bond that already exists

If a "transition-state ring" traces atoms that are already covalently
bonded in the skeletal structure (which is most of them — in a 4-membered
pericyclic TS, typically 3 of 4 edges are real bonds and only 1 is the new
forming contact), **do not** draw a second, colored, dashed line on top of
the existing solid black bond that chemfig already drew. Two things go
wrong:
1. It's redundant — the real bond is already drawn.
2. TikZ's dash pattern lands differently on each segment depending on its
   exact length, so some overlaid edges render as visibly dashed and others
   render as solid-looking (dash phase happens to cover the whole short
   segment). The inconsistency, not just clutter, is what reads as "several
   different kinds of lines" to a viewer.

**Fix:** dash only the edge that is *not* an existing bond (the new
forming contact — e.g. the migrating H to its new heteroatom). Leave the
real bonds as the plain solid lines chemfig already drew. This alone
removes most of the visual noise in this style of diagram.

## 5. Curly-arrow `to[bend left/right=N]` — reason about which way it bulges

`to[bend left=N]` bulges the arc to the **left of the direction of travel**
(start→end), where "left" is a 90° counterclockwise rotation of the
start→end vector — i.e. exactly like walking forward and knowing your own
left hand. `bend right` is the mirror.

This matters because a generic `bend left/right=40` chosen without checking
which way it bulges will often dip the arc **toward** the vertex atom's
label instead of away from it — especially for a chord connecting two bond
midpoints that meet at a sharp interior ring angle. Symptom: the arrow looks
like it's crossing through or hugging the atom's text rather than sweeping
cleanly past it.

Practical method:
1. Compute (or estimate) the ring's centroid.
2. For each arrow's start→end chord, check whether "bend left" or "bend
   right" moves the arc *toward the centroid* (ring interior) or *away from
   it* (toward the vertex label).
3. Pick whichever bulges toward the interior. This consistently produces
   arrows that hug just inside the ring rather than poking out through
   substituent text.
4. If the ring is small/crowded, `atom sep` (see §7) may matter more than
   any amount of bend-angle tuning — a cramped ring makes even geometrically
   "correct" arrows look like tiny disconnected hooks because the chord
   they're drawn on is short and `shorten <>` eats a fixed absolute amount
   of an already-short arc.

**Exception (seen with σ-complex deprotonation).** For a very short
"C–H bond → adjacent ring bond" arrow, the interior of the ring may already
hold a charge mark, and the chord is only ~0.5 bond long. There the arc that
clears the labels was the one bulging *outward*, with a large bend
(`bend right/left=90`–`105`) and a longer H bond (`-[:90,0.9]H`). The arrow
from the base to that H needs the opposite check: pick the side that keeps it
away from the nearby NO₂/label (which was *not* the side toward the ring).
Always decide by looking at the render, not by the rule alone.

## 6. `\charge{angle:dist=sym}{atom}` — wrap only the atom you mean, and check what angles are already occupied

Two independent bugs, both real:

**a. Wrap only the single atom letter, not a multi-character group.**
`\charge{...}{NH_2}` centers the mark over the *whole group's bounding box*
(N, H, and the subscript 2 together), so the charge visually floats between
the letters rather than over the nitrogen specifically. Wrap just the atom:
`\charge{90:7pt=$\scriptstyle\bullet\!+$}{N}H_2`. This exact pattern
(`\charge{...}{N}H_3`) is in the chemfig manual's own examples — it's the
documented idiom, not a workaround.

**b. The angle is absolute, so it can accidentally coincide with an
existing bond direction.** If an atom already has bonds/dashed-contacts at
certain absolute angles (e.g. an incoming ring bond at 210°), placing a new
branch or charge at an angle close to one already in use draws it crossing
or overlapping that existing line — even though the angle "looks reasonable"
in isolation. Symptom seen here: a branch H placed at exactly the reverse
angle of the incoming ring bond rendered on top of that bond, crossing
into a neighboring label, and the charge mark (at a nearby angle) ended up
floating ambiguously between two atoms instead of sitting clearly over one.

**Fix — before picking any angle for a charge or branch substituent:**
1. List every direction already occupied at that atom: every real bond
   (incoming and outgoing) and every dashed/overlay contact, as absolute
   angles.
2. Sort them and find the largest open gap(s).
3. Place new marks inside that gap, with real separation from both its
   edges and from each other (don't cram a charge and a branch atom into
   the same 20° sliver — spread them, e.g. one at the gap's 1/3 point and
   one at its 2/3 point).
4. Verify in an isolated test file (§1) before touching the full document.

## 7. `atom sep` / crowding, and the overfull-hbox trap

If a ring looks cramped no matter how arrows are tuned, increasing
`atom sep` (and correspondingly `compound sep`) globally is a legitimate
fix — but check the log afterward for `Overfull \hbox`. A wider molecule
can push the whole scheme past the text width. Fix by tightening page
margins (e.g. `\usepackage[margin=0.75in]{geometry}`) rather than leaving
the warning or shrinking back down.

**Never fix width with `\resizebox` / `\scalebox` on a scheme that has named
atoms** (see §11). The levers that work instead are in §12.

## 8. `\arrow` / `\+` / `\chemname` vertical alignment

In a `\schemestart ... \schemestop` sequence, the reaction arrow appears to
vertically center itself relative to the tallest neighboring structure.
A structure with a ring towers above its own baseline; a flat chain (e.g.
a small byproduct like ketene or ethene with no ring) does not — so it
visually "sags" below the arrow even though both structures' first atoms
sit on the same nominal baseline.

**Fix:** wrap the molecule in `\raisebox{Npt}{...}` to nudge it up — but
wrap the `\+` separator **together with** the `\chemname{...}{...}` group
in the *same* `\raisebox`, not separately. Raising only the molecule and
leaving the `+` at its original height just relocates the misalignment
between the `+` sign and the molecule instead of fixing it. Tune `N`
empirically (start around 20pt for a typical `atom sep`) and check with a
tight crop across the arrow/molecule row (§2).

## 9. Rings: vertex order, explicit angles, and generating strings by script

- **Find the vertex order of `*6` with a numbering test** instead of guessing:
  `\chemfig{*6(-1-2-3-4-5-6-)}`. In v1.71 the ring is pointy-top/bottom, the
  unnamed first atom is the **lower-left** vertex and the atoms then run
  **counter-clockwise** (lower-left, bottom, lower-right, upper-right, top,
  upper-left). My first attempt assumed the opposite and put substituents on
  the wrong vertices.
- **Inside a ring, a bond with no angle is not 0°.** `-[:90]NH-C(=[:90]O)-CH_3`
  inside a ring branch drew the `-C` bond downward (it follows the ring's
  default), folding the substituent onto the ring. Give every bond in a
  substituent chain an explicit angle: `-[:90]NH-[:0]C(=[:90]O)-[:0]CH_3`.
- **Generate ring strings with a script** when you need several Kekulé or
  charge variants of the same ring. Specifying each form as (set of double
  bonds, substituents per carbon) removes the hand-written-string errors, and
  the chemistry can be checked on the data rather than on the string:

```python
# ring-string generator for chemfig *6 rings (chemfig 1.71 start/order verified with a numbering test)
# Default *6: pointy top/bottom; the unnamed start atom is LOWER-LEFT; atoms then go COUNTER-CLOCKWISE
# (lower-left, bottom, lower-right, upper-right, top, upper-left).
ORDER = ['C5','C4','C3','C2','C1','C6']      # phenacetin numbering: C1 top, C4 bottom
def D(*pairs): return {frozenset(p.split('-')) for p in pairs}
def ring(doubles, branches=None, names=None):
    branches, names = branches or {}, names or {}
    bond = lambda a, b: '=' if frozenset((a, b)) in doubles else '-'
    s = '*6('
    for i, a in enumerate(ORDER):
        if i: s += bond(ORDER[i-1], a)
        if a in names: s += '@{%s}' % names[a]            # @{name} goes right before the atom
        if a in branches: s += '(%s)' % branches[a]       # branch strings carry explicit [:angle]
    return s + bond(ORDER[-1], ORDER[0]) + ')'
if __name__ == '__main__':
    print(ring(D('C1-C2', 'C3-C4', 'C5-C6'), {'C1': '-[:90]NH-[:0]C(=[:90]O)-[:0]CH_3', 'C4': '-[:-90]OCH_2CH_3'}))
```

- **Resonance-contributor bookkeeping.** For each drawn form check: (i) every
  sp² ring carbon has exactly one double bond except the cationic one (none)
  and the sp³ carbon (none); (ii) the + sits on the carbon with no double bond.
  In a ring the cation moves by one electron shift to the carbon two positions
  away, so the contributors form a chain (for attack at C2: C3⁺, C5⁺, C1⁺),
  and the heteroatom-stabilised form (C1=N⁺ or C4=O⁺) goes **next to its
  parent** (C1⁺ or C4⁺). Check any reorder suggestion against this chain
  rather than accepting it: one proposed order (C1⁺, C5⁺, C3⁺, N⁺) still left
  N⁺ two shifts from its parent.

## 10. Charges on atoms and inside rings (extends §6)

- `\charge{..=\scriptstyle\oplus}` needs math mode outside math: write
  `\charge{90=$\scriptstyle\oplus$}{N}`. Bare `\scriptstyle` gives "Missing $".
- A charge inside the ring (cation on a ring carbon) can be an invisible-bond
  branch pointing from the vertex toward the centre:
  `(-[:ANG,0.6,,,draw=none]\chemabove{}{\scriptstyle\oplus})`, where ANG is the
  vertex angle + 180°.

  | vertex (pointy-top ring) | C top | upper-right | lower-right | bottom | lower-left | upper-left |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
  | ANG toward centre | −90 | −150 | 150 | 90 | 30 | −30 |

- **Vertical branches (ANG = ±90) land in the wrong place.** `\chemabove` adds
  the label height, so for the same coefficient 0.6 the mark sat ≈0.7–0.77
  bond-lengths from the bottom vertex (nearly the ring centre) and ≈0.42–0.5
  from the top vertex, while diagonal branches sit at 0.6. Compensate:
  coefficient ≈0.35 for ANG 90, ≈0.87 for ANG −90 gave ≈0.6 for both.
  Re-measure after changing `atom sep` or font size.
- **Charge too far from, or colliding with, its atom:** `\charge` keeps
  `extra sep` (default 1.5 pt) from the atom's node box. Change it in a group
  around just that structure, `{\setcharge{extra sep=0.75pt}\chemfig{...}}`
  (or `3pt` plus a `{\tiny$\oplus$}` mark for O=N⁺=O, whose + collided with N).
  Wrapping a `\chemfig{}` in braces inside a `\schemestart` item works.
- **Lone pair direction follows the arrow.** For a base `B:` drawn with
  `\charge{ANG=\:}{B}`, choose ANG on the side the arrow leaves from (−90 when
  the arrow starts below B), so the arrow visibly originates at the pair.

## 11. Named atoms and `\chemmove` overlays

- **Where `@{name}` goes.** Directly before the atom or before the `\charge`
  macro: `O=@{nA}\charge{90=$\scriptstyle\oplus$}{N}=O` works; putting it
  inside the charge's atom argument (`{@{nA}N}`) fails with "No shape named".
  In a ring string, write it right after the bond and before the branch
  parentheses (the generator in §9 does this).
- **Use unique name prefixes per scheme** (`nita1`, `nitb1`, …). Names are
  document-global through the `.aux`; short names like `a1` can collide with
  other schemes in the same report.
- **Do not scale boxes holding named atoms.** `\resizebox`/`\scalebox` around a
  scheme moved the overlay arrows (an arrowhead landed on the far O of NO₂⁺
  instead of N) because the remembered node positions are the unscaled ones.
  Reduce size through font size, `atom sep` and `compound sep` instead (§12).
- **No `calc` library needed.** Bond midpoints:
  `\path (a) -- coordinate[midway] (m) (b);`; label offsets:
  `\node at ([shift={(ANG:0.27cm)}]a1) {1};`. Arrow style used:
  `\draw[-{Stealth[length=4pt,width=3.5pt]},shorten >=1.5pt] (m) to[bend left=25] (n);`.
- Ring numbering labels for the text: place C2, C3, C5, C6 outward along the
  vertex angle and C1/C4 beside their substituent bond (±160°), so they do not
  sit on the inner double-bond lines.

## 12. Fitting a scheme to the text width without scaling

1. **Measure, don't guess.** Wrap each row:
   `\settowidth{\tmpw}{<scheme>}\typeout{WIDTH \the\tmpw\space of \the\linewidth}`
   (with `\newlength{\tmpw}`) and read the numbers in the log; overfull-box
   warnings only appear once it is already too wide.
2. **Levers, in the order that worked:** `compound sep` (5em → 2.5em saved the
   most), compact labels (`NHCOCH_3` instead of the full N–C(=O)–CH₃ saved
   ≈25 pt per structure), `\footnotesize` for the whole block (rings and text
   shrink together because `atom sep` is in em), then `atom sep` (1.9em → 1.75em).
   Split a scheme into two rows rather than shrinking below ≈8 pt.
3. **Arrows shrink with `compound sep`.** Arrow length behaves like
   `coefficient × compound sep − 2 × arrow offset`; after cutting `compound sep`
   the arrows collapsed to arrowhead stubs. Restore with a smaller
   `arrow offset` (0.4em) and larger coefficients (`\arrow{->}[,1.1]`,
   `\arrow{<->}[,0.95]`). `arrow coeff` alone had no visible effect.
4. **Scope the settings** so other schemes are unaffected:
   `\begingroup\setchemfig{atom sep=1.75em,compound sep=2.5em,arrow offset=0.4em}\footnotesize … \endgroup`.
5. Captions placed with `\par\bigskip … \par\medskip\vspace{1.5ex}` before the
   structures; without it the caption text overlapped the top atom labels.

## 13. Packaging for a Markdown / pandoc report

- Give the user the scheme as a standalone `.tex` file for `\input{...}` **and**
  as a Markdown block (```` ```{=latex} ````); keep the two byte-identical and
  check it with a script (regex the fenced blocks and compare to the files).
- State the packages needed (here `chemfig`, `mhchem`) and that it needs two
  compiles. No `calc` is required (see §11).
- If the user hand-edits the `.tex` (e.g. charge spacing), **edit their copy
  with targeted replacements that assert each match is unique** and keep their
  comment lines; do not regenerate from your script and overwrite their edits.
- Multi-line compound names under a structure:
  `\chemname[1.5ex]{\chemfig{...}}{\footnotesize\shortstack{line1\\line2}}`;
  an "or" between two products:
  `\arrow{0}[,0.01]\hspace{2mm}\raisebox{6ex}{\textit{or}}\hspace{2mm}\arrow{0}[,0.01]`.

## 14. Reviewing and delivery workflow

- When you crop two regions of a render into one image for inspection, label
  them or keep them separate; a stitched crop with a cut row looked like a
  rendering bug in the diagram when it was only the crop.
- **Verify the export step before reporting.** A script that writes the final
  `.tex`/`.md`/PDF crashed on a leftover duplicate `%`-format block; the
  drawings were fine but nothing had been delivered. After exporting, `ls` the
  output folder (and compare `.md` blocks to `.tex`) and say plainly if a step
  failed instead of describing the files as done.
- Chemistry review of a scheme: check formal charges balance at every step,
  each contributor is a valid Kekulé structure, and the product's substituent
  is on the carbon that was attacked. Reaction-context checks matter too:
  with 70 % HNO₃ in acetic acid and no H₂SO₄, nitric acid acts as its own acid
  (2 HNO₃ ⇌ H₂NO₃⁺ + NO₃⁻, then H₂NO₃⁺ ⇌ NO₂⁺ + H₂O). As far as I know the NO₂⁺
  concentration is small in 70 % (water pushes it back) but a strongly
  activated ring still reacts; other pathways (e.g. nitrous-acid catalysis)
  may contribute and were not checked against the course text. Do not draw
  H₂SO₄ if the procedure has none.

## 15. Placing sp³ substituents on a σ-complex without collisions (worked example)

Applying §6b to a pointy-top ring: the sp³ carbon's two exocyclic positions
are symmetric about its outward direction (30° for the upper-right vertex,
−30° for the lower-right). Pairs that worked: upper-right sp³ → H at 90° (bond
×0.9) and NO₂ at −30°; lower-right sp³ → NO₂ at 10° and H at −70°. NO₂ straight
down from the lower-right vertex (−80°/−90°) ran into the `OCH₂CH₃` label at
the bottom vertex.

## 16. Drawing a bridged or 3D molecule from coordinates

Used for the Diels-Alder adducts of phencyclone (a cage with a phenanthrene
ring system, six rings in all). Hand-writing such a string did not work; a
script did.

- **Project, then round.** Take 3D coordinates (RDKit or a molfile), project
  them with one 2 x 3 matrix, and write every bond as `-[:angle,length]` with
  the angle a multiple of 15° and the length a multiple of 0.05. Round with
  **error feedback**: each bond aims at the true 2D position of its end atom
  starting from the already rounded position of its start atom, so the error
  never accumulates along the chain.
- **Ring closures are hooks.** A tree of `-[:a,l]` bonds plus `?[name]` at the
  two ends of every closing bond. Syntax tested in 1.71: a hook on an
  unlabelled atom `-[:30,1.2]?[h1]`; an empty first atom with a hook
  `\chemfig{?[a]?[b]...`; two hooks on one atom; a closing bond with type and
  TikZ style `?[h,{=},{cfF}]` (third braced argument).
- **Line weight by TikZ style name, not by option text.**
  `\tikzset{cfB/.style={line width=0.5pt}}` inside the group, then
  `-[:30,1.0,,,cfB]` in the bond's fifth field. This avoids the `=` problem
  inside a bond option. `draw=none` in the same field gives an invisible
  segment, and `\setchemfig{bond style={cfM}}` sets a default for flat molecules.
- **A back bond that passes behind a front bond** is drawn as stub, gap
  (`draw=none`), stub. A hook closure cannot be split like that, so choose the
  spanning tree (Kruskal with forced edges, iterated) so that every bond
  needing a gap is a tree bond. Four crossings still could not be gapped
  because they lie within 0.2 of an atom; they show as a line touching a vertex.
- **An orthographic camera cannot give a clean cage.** All 740 admissible views
  (3° grid) left at least one bond at 14 to 20 percent of its length in at
  least one isomer. A general affine matrix (shear and non-uniform scale)
  scored clearly better and keeps the flat ring system close to its true shape.
  Normalise the matrix scale when searching, or the optimiser "improves" by
  making the picture bigger.
- **Mirror and depth freedom.** A molecule with a mirror plane has two
  equally correct 2D pictures (mirror image, and reversed depth). Use it to
  put the ring system in front.
- **Proof, not eyeballing.** A tool that parses the chemfig string back into a
  graph (hooks included, gap stubs contracted) and compares it with the
  reference graph catches a wrong atom count or a wrong bond at once.
  Run it on the **final rounded** drawing. Formula and mass balance of any
  intermediate are checked separately in RDKit. For a stereo label ("endo, exo
  face"), fit the 3D reference to the drawn 2D points and compare the
  relative RMSD with the other isomers (right isomer 0.04 to 0.05, runner-up
  0.19 to 0.24 here).

## 17. Faithful is not the same as legible

A classmate's pre-lab drew the same adduct far more readably (by her account
in about nine minutes, against about two hours here). Her PDF has no embedded images, one stroke width and one red; the
list below is what her render does differently from ours. Her source was not
seen, so these are causes read off the drawing, not known facts.

1. **One line weight.** Three weights by depth (0.5 / 0.8 / 1.5 pt) with a bold
   front ring over a thin cage made the back bonds look like stray hairs.
2. **A viewpoint chosen per structure.** One shared camera for the reaction
   scheme, the stereo grid and the thermal scheme forced the cage over the
   ring. A picture whose message is "only Ha and Hb reach the ring" needs a
   view in which that is visible.
3. **Draw less.** Fewer back bonds and the surviving C=C as a short stub make
   a cage readable. Every bond drawn, with white gaps at crossings, reads as
   a dashed tangle.
4. **Regular rings.** Rounding to 15° and 0.05 distorts a ring in a skewed
   projection; hers were near-regular hexagons. If the rounding rule is not
   essential, relax it for the rings.
5. **Colour that carries the argument.** Ha, Hb and C7 in red.

Decide at the start which kind of drawing is wanted: a **derived** one (checked
against 3D, dense) or a **schematic** one (a chosen viewpoint, simplified,
fast). Ask, and say what each costs. For a printed pre-lab the schematic one
is usually the right choice; the derived one suits a report where the claim
needs proof. The derived adduct took hours and read worse.

## 18. Layout gotchas in multi-structure rows and grids

- `\\[2.5ex]` in a `tabular` is a rule of that depth: it adds no gap under a
  row that is already deeper. Use `\noalign{\vskip 2.5ex}`.
- `\begin{tabular}` inside `\chemname` collapses its rows. Use `\shortstack`
  (with struts so that first lines align).
- `\fbox{\parbox[c][H]{W}{...}}` overflows without a visible sign except an
  Overfull warning when the content is wider than W. Grep the log. To match an
  unboxed cell to a boxed one, pad it with
  `\hspace{\dimexpr\fboxsep+\fboxrule\relax}`.
- **`\chemname` does not widen its slot.** Two long captions on neighbouring
  compounds ran into each other. Fixed-width `\parbox[t]{W}{\centering ...}`
  captions with `\hspace*{...}` offsets fix it (here -1.0 cm and +0.7 cm).
  Adding a space after the caption text does nothing.
- **A scheme wider than the text** can be centred and allowed to overhang both
  margins equally with `\makebox[\textwidth][c]{\hspace*{shift}...}`. Do this
  only when the author allows it (here about 1 cm each side), and look at it
  on the printed-size page.
- Arrow labels go inside the braces and the geometry after:
  `\arrow{->[\footnotesize toluene, reflux]}[,2.0]`. A downward arrow
  `\arrow{->[label]}[-90,2.8]` rotates its label; wrap it in `\rotatebox{90}{...}`
  to read it horizontally. The arrow length is the coefficient times
  `compound sep`, less the `arrow offset` (so §12 item 3 applies to rows too).
- A one-row copy of a grid (four boxes in a row) needed shorter titles and
  `\scriptsize` box text; keep the original grid file and make the row a copy
  (a generator option), so either can be used.

## 19. Building the scheme into a pandoc / pdfmd report

- Compile the scheme alone first, with the vendored chemfig ahead of any
  system one: `TEXINPUTS=<vendor dir>//:` (note the `//:`), twice, with
  `lualatex` if the report uses it.
- **Do not trust a preview.** The real build showed two product captions
  running together that the preview had not. Open and read every page of the
  real PDF at print size.
- A `pdfmd` build of the whole report takes 40 to 60 s. A foreground shell
  limit of 120 s killed it once and left the **old PDF** in place, which was
  then mistaken for the new build. Run it in the background and check that
  the PDF changed (time stamp, page count).
- **Judge the page budget by real pages.** Count pages and look at what is
  on the last one. Do not grep for the "References" heading: a heading can sit
  on page 5 while its entries run on to page 6. Plot height is a good lever:
  an 8 cm IR plot gave exactly 5 pages, 8.5 cm gave 6, 7.5 cm left slack.
  A generic key (for example the vendor's safety-data-sheet page) in place of
  a long per-compound entry shortens the references.
- A scheme in markdown is `\input{../schemes/fig-....tex}` in a
  ```` ```{=latex} ```` block; keep the figure folder next to the report folder
  and the bibliography key in the shared `.bib`.

## 20. Checklist before calling a mechanism diagram done

- [ ] Two `pdflatex` passes minimum; log has no errors/warnings/overfull.
- [ ] For every "TS ring": are all-but-one of its edges already real bonds?
      If so, only the genuinely new contact is dashed.
- [ ] For every ring built from a chain of `-[:angle]` bonds: did you check
      convexity (§3), and does an analogous ring elsewhere use the *same*
      angle scheme, not just the same closing angle?
- [ ] For every curly arrow: does its bend direction sweep toward the ring
      interior, away from vertex labels?
- [ ] For every `\charge` or branch substituent: did you list the atom's
      already-occupied angles and place new marks in the open gap, with
      separation from each other?
- [ ] Does every named molecule in the scheme sit at the same visual height
      as the reaction arrows, including flat/ringless byproducts?
- [ ] Compare any "this looks smaller than that" impression with equal-scale
      crops (§2) before treating it as a real geometry bug.
- [ ] `*6` vertex order tested with a numbering ring; every bond in a ring
      substituent chain has an explicit angle (§9).
- [ ] Each resonance form passes the Kekulé/charge check and the contributors
      form a one-shift chain (§9); in-ring `+` marks sit at a consistent
      distance from their vertices, including vertical ones (§10).
- [ ] Named atoms are uniquely prefixed, `@{}` placed before the atom, and no
      `\resizebox`/`\scalebox` around a scheme with `\chemmove` (§11).
- [ ] Row widths measured with `\settowidth`; arrows still have visible
      shafts after changing `compound sep` (§12).
- [ ] `.md` blocks identical to the `.tex` files; output folder listed to
      confirm every file exists (§13, §14).
- [ ] A drawing made from coordinates: topology tool run on the final
      rounded string, stereo fit checked, every ring closure a hook (§16).
- [ ] Asked whether the author wants a derived or a schematic drawing before
      starting, and compared the result with a good hand drawing at equal
      scale (§17).
- [ ] Captions of neighbouring compounds do not touch; no `\\[..]` gap relied
      on under a deeper row (§18).
- [ ] The real report was rebuilt in the background, the PDF really changed,
      and every page and every reference was looked at (§19).
