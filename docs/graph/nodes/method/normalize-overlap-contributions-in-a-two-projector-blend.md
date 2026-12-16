# Normalize overlap contributions in a two-projector blend

Method · `method:normalize-overlap-contributions-in-a-two-projector-blend`

Balance overlapping projection channels on a linear brightness scale before judging the seam.

- Source: docs/methods-compositing-vfx.md#normalize-overlap-contributions-in-a-two-projector-blend
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#normalize-overlap-contributions-in-a-two-projector-blend)

## Decide

Keep each projector’s blend mask editable and compare the overlapping contributions in a declared linear brightness space. Set the intended combined reference before grading.

## Expected artifact

Expected combined linear contribution is 1 in the normalized case and 2 in the control before clipping. Read one overlap probe and one unaffected probe, and check the displayed seam under the same transform.

## Check

Project an original constant-value tile through two synthetic channels. At one overlap point use weights 0.4 and 0.6. Compare with giving each channel weight 1 at that point.

## Failure clue

Expected combined linear contribution is 1 in the normalized case and 2 in the control before clipping.

## Provenance

[openFrameworks/openFrameworks at pinned source](https://github.com/openFrameworks/openFrameworks/blob/7d52b4efb101d23b882ae3ed89d94df7d9f5b06d/libs/openFrameworks/gl/ofFbo.cpp) · [Terms](https://github.com/openFrameworks/openFrameworks/blob/7d52b4efb101d23b882ae3ed89d94df7d9f5b06d/LICENSE.md) (MIT core; dependencies retain independent notices).
