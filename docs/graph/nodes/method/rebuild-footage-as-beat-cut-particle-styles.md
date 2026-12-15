# Rebuild footage as beat-cut particle styles

Method · `method:rebuild-footage-as-beat-cut-particle-styles`

Turn a source clip into particle renditions using per-frame colour, depth and subject masks, then switch styles on a beat grid with graded hit feedback.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/pluvio9yte-662953.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: beat grid style switch, depth mask particles, particle footage effect

## When to use

Stylising real or generated footage into particle art synced to music.

## Decide

Choose footage with a whole subject, clean background and clear action hits; keep depth and mask stable within a shot.

## Inputs

A clip, a depth model, a segmentation model, a tempo.

## Method

Extract per-frame colour, depth and subject mask plus shot cuts; define 4-6 styles as rules for placement, size and colour (flat or depth-pushed); quantise time into beat cells of whole frames; keep a schedule table mapping cells to style; add light, medium and heavy feedback on detected hits; preview a few frames per step before the full render.

## Expected artifact

A schedule table and a particle film.

## Check

Render a density ladder side by side to choose; check depth/mask flicker within shots.

## Failure clue

Particles jitter because depth was estimated per frame without shot-level smoothing.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (particle effect workflow prompt)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:rebuild-footage-as-beat-cut-particle-styles provenance names 'yihui dev awesome opus5 5 videos'
