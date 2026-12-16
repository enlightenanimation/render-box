# Check flat-foldability with Kawasaki and Maekawa

Method · `method:check-flat-foldability-with-kawasaki-and-maekawa`

Test each interior vertex of a crease pattern: mountain minus valley count is plus or minus two, and alternating angle sums are 180 degrees; draw the pattern with mountain/valley colouring.

- Source: https://github.com/zhubryan/foldforge/blob/31c6d4e1dffa4aee5d466a26511f36dab0025eb2/tests/test_geometry.py
- First published 2026-07-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/ZhuBryan/FoldForge)
- Also called: crease pattern, flat foldable, kawasaki theorem, origami
- 'crease pattern' also names, in rank order: `repo:zhubryan/foldforge`
- 'origami' also names, in rank order: `style:paper-collage-clay-and-stop-motion`

## When to use

A crease pattern must fold flat.

## Decide

Check local conditions per vertex before simulating.

## Inputs

Crease pattern with M/V assignment.

## Method

For each interior vertex sort creases by angle; check Maekawa count and Kawasaki alternating sums; report failing vertices.

## Expected artifact

Per-vertex pass/fail and a coloured diagram.

## Check

Classic bases (bird, waterbomb) pass.

## Failure clue

Passing local checks but global self-intersection (needs layer ordering).

## Provenance

github.com/zhubryan/foldforge notebooks/M0_geometry.ipynb

## Links

- part of [FoldForge](../repo/zhubryan--foldforge.md) (`repo:zhubryan/foldforge`): method:check-flat-foldability-with-kawasaki-and-maekawa summary names 'crease pattern'
