# Join reordered particle cache frames by ID

Method · `method:join-reordered-particle-cache-frames-by-id`

Keep trails attached to the same particle when row order changes in an exported cache.

- Source: docs/methods-simulation-physics.md#join-reordered-particle-cache-frames-by-id
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#join-reordered-particle-cache-frames-by-id)

## Decide

Require a stable integer ID to match surviving particles between frames, and preserve explicit births and deaths. Save ID-to-position rows before interpolation.

## Expected artifact

Expect midpoint X=1 for A and X=11 for B. Check duplicate IDs are flagged and inspect the editable paths for false crossing.

## Check

Start with A at X=0 and B at X=10. Move them to X=2 and X=12 while reversing the exported row order. Compare an ID join with joining by position in the file.

## Provenance

[wdas/partio at pinned source](https://github.com/wdas/partio/blob/cb91fd734fce64d01a3ff8fc4f293e7142c1838a/src/lib/Partio.h) · [Terms](https://github.com/wdas/partio/blob/cb91fd734fce64d01a3ff8fc4f293e7142c1838a/LICENSE) (BSD-3-Clause conditions).
