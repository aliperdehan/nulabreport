# chemfig reaction-mechanism diagrams: a debugging guide

Written after a long back-and-forth fixing a two-panel mass-spec fragmentation
scheme (dashed pericyclic TS rings + curly arrows) in chemfig/TikZ. Every
item below is a bug that actually occurred, not a hypothetical. Read this
*before* touching a chemfig mechanism diagram — most of the "cursed" visual
results below took multiple render-inspect cycles to run down, and every one
of them is preventable if you check for it up front instead of eyeballing
the output and guessing.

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

## 9. Checklist before calling a mechanism diagram done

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
