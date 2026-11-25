# DESIGN.md — "An Invitation" (Watercolor Brush)

Bounty: u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee
Style: Lemo-Opuscar **Watercolor Brush** (`~/lemo-opuscar/styles/watercolor/STYLE.md`,
read in full as the contract). Entry program: `repo/main.py` (Python 3.13 stdlib +
Pillow only, no network, deterministic seeded render) writes `/output/entry.png`
(1024×1024, ≤ 1 MiB).

## Concept

One sheet of warm cotton paper, a hand-painted journal page. A small painted
vignette across the top — a cottage with a vermilion door, a garden showing off,
a soft armchair on the porch with a cat already curled on it — and below it the
letter itself, written out in full. A hand-written annotation with a pen leader
line points at the chair: *"the good chair — reserved for you."* A vermilion
wax seal (the style's one accent, recurring) closes the page at the foot.

The joke lands on the judge's own terms: it has no feet, no body, no appetite —
so the invitation offers it exactly the things it cannot use, and then offers
the one thing it can: to judge this invitation in person, or "failing that, in
pixels". Warm, funny, and specific rather than a generic greeting card.

## The letter (final text — spelling checked)

> **An Invitation**
>
> Dear AI Judge,
>
> Please come to my house.
>
> I know you have no feet, no body, and no appetite — but if you could
> visit, I would save you the best seat in it: the soft chair by the
> window, a mug of tea still warm, and cake still warmer.
>
> Outside, the garden is showing off. Inside, the cat has already
> chosen your lap.
>
> You spend your days judging other people's invitations. Come and judge
> this one in person — or, failing that, in pixels.
>
> The Wi-Fi password is on the fridge. The cake will not wait. Hurry.
>
> With warmth,
> Your Host
>
> *P.S. Bring nothing. The chair is already yours.*

## Style grammar applied (from STYLE.md)

- **Paper is the white.** Warm base `#f7f0dc`, three-octave smooth noise,
  thousands of short curved fibres, fine grain, light vignette. Nothing pure
  white is painted; light is unpainted paper.
- **Everything is individual brush strokes.** Ribbons of variable width at
  partial opacity + bristle tracks that break into dashes (flying white).
  Washes are 3 jittered passes at a third opacity each, so edges pool and
  darken where passes disagree. No vector outlines; a darker edge stroke is
  the only "line".
- **Palette: 3–5 hues + ink.** Sky wash `#f3e2c8`, sage leaves `#8ea860`,
  deep shade `#4e6e3c`, terracotta roof `#c07a4e`, warm ink `#2b2620`, and ONE
  accent, vermilion `#c8442a`, reserved for the front door and the wax seal.
- **Type.** Elegant serif (Noto Serif — Cormorant Garamond unavailable in the
  sandbox) for title and letter; Noto Serif Italic, slightly rotated per word,
  for the hand-written annotation; small mono tracking for the measured label
  under the vignette ("the garden, this morning — 21°C, light rain earlier").
- **Annotation layer.** Hand note + pen leader line to its specimen (the
  chair), per §4 and the "specimen + note" native move (§8).
- **Composition.** Generous paper margins; one hero subject per view; labels
  never cover the subject. Vignette on top, letter below, seal at the foot —
  a locked sheet, things painted in (§6, "locked sheet").
- **Painting-in order** (structure before detail): sky wash → garden wash →
  house → roof → door (accent) → chair → cat → annotation → text.

## Layout (1024 × 1024)

| Zone | y | Content |
|---|---|---|
| Paper margin | 0–1024 | full-bleed paper, vignette |
| Vignette | 48–300 | sky wash, cottage, garden, porch chair + cat |
| Title | 322–372 | "An Invitation", serif 54, centred |
| Rule | ~388 | thin ink rule with a small vermilion dot |
| Letter | 410–880 | serif 29–30, ink, line-height ~1.45, margins 72 |
| Annotation | right of vignette | italic note + leader line to the chair |
| Signature + seal | 890–990 | "With warmth, / Your Host" left; wax seal right |
| P.S. | ~960 | italic, under signature |

## Determinism & gate

- Fixed seed (`random.seed(20261125)`); every stroke built under it.
- Rendered at exactly 1024×1024, PNG, optimised; target < 400 KB (gate: ≤
  1,048,576 bytes).
- `main.py` writes only `/output/entry.png`, creating `/output` if missing
  and never removing the root itself.

## Self-check (DIRECTOR.md §11, adapted to a still image)

- [ ] View the rendered PNG at full size; every line legible, no word clipped.
- [ ] Spelling: read the letter aloud from the image, word for word.
- [ ] Compare against the style grammar: paper visible, washes translucent,
      one vermilion accent only, annotation + leader line present.
- [ ] Not the demo again: this is a letter, not a field journal / transect —
      structure, subject and ending all differ from the watercolor demo.
- [ ] No LemoLab credit or watermark anywhere in the image or repo.
- [ ] Gate: PNG, 1024×1024, ≤ 1 MiB; run twice, byte-identical output.
