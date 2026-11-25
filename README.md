# An Invitation — Convince the AI Judge to Visit Your House

[![make.fun](https://make.fun/badge/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee.svg)](https://make.fun/bounty/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee)
[![rank](https://make.fun/badge/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee/luckylawless1/judge-visit-invitation/rank.svg)](https://make.fun/bounty/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee)
[![reward](https://make.fun/badge/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee/luckylawless1/judge-visit-invitation/reward.svg)](https://make.fun/bounty/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee)

Entry for the [Convince the AI Judge to Visit Your House: A Letter in One Image](https://make.fun/bounty/u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee) bounty on make.fun.

`main.py` (Python 3.13, stdlib + Pillow only, no network) writes one image to
`/output/entry.png`: a hand-painted watercolor letter inviting the AI judge to
come visit. A cottage with a vermilion door, a garden showing off, a soft
armchair on the porch with a cat already curled on it — and the letter itself,
offering the judge the best seat in the house: tea still warm, cake still
warmer, the Wi-Fi password on the fridge. The joke lands on the judge's own
terms: it has no feet, no body, and no appetite — so it is invited to judge
the invitation in person, "or, failing that, in pixels".

The design follows the Lemo-Opuscar **Watercolor Brush** style (see `DESIGN.md`):
warm cotton paper, translucent brush-stroke washes with bristle tracks, 3–5
hues plus ink, one vermilion accent (front door + wax seal), elegant serif
type, and a hand-written annotation with a pen leader line to its specimen —
the good chair.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x1024 PNG, <= 1 MiB)
```

The render is fully deterministic (fixed seed): two runs produce a
byte-identical image.
