# Review a pixel sprite as a flat 1x silhouette with blind dual review

Method · `method:review-a-pixel-sprite-as-a-flat-1x-silhouette-with-blind-dual-review`

Before outlining or shading, check a flat unoutlined silhouette at native size; after rendering, send review packets to two separate reviewers (art and context) that exclude the author's arguments and each other's scores, and require repair below a threshold.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/AUTONOMOUS_ROADMAP.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: blind review, pixel art QA, silhouette check, sprite review
- 'blind review' also names, in rank order: `method:iterate-until-verified`, `method:screen-records-with-two-blind-reviewers-and-a-mechanical-merge`, `verifier:blind-audiovisual-review-packet`
- 'sprite review' also names, in rank order: `verifier:pixel-art-cold-read-and-validate-review`, `verifier:read-only-pixel-sprite-critique`

## When to use

A generated sprite, animation or tileset must be accepted for a game without a human artist checking every asset.

## Decide

Shape first: if the object is not recognisable as a flat 1x silhouette, change the shape before spending effort on shading. Separate reviewers, packet-bound evidence, and a score below 3 of 4 forces a change, not a re-score.

## Inputs

Draft spec; native and 4x renders; review profile (item, character, animation, tileset).

## Method

Render the flat silhouette at 1x; make sure thin tips have their own body pixel and holes leave room for a rim. Then outline, shade and render. Create a review packet per role listing every generated view with its hash. Each reviewer inspects every native and 4x frame and scores against role criteria (pivot, collision, sorting, direction, seams, scale). Repair a copy, re-render, compare at native size with changed pixels marked. Mark rejected work so a renamed or padded copy stays rejected.

## Expected artifact

Review packets with per-view hashes, scores and repaired assets.

## Check

Every view listed in the packet was inspected; repaired assets differ from rejected ones in the reported region.

## Failure clue

Approval inferred from an empty findings list; a score raised without changing pixels; a rejected design recoloured and resubmitted.

## Provenance

Tolgrim-arch/PixelAI-Tools SKILL.md, docs/reconocimiento-de-fallos.md, GENERATION_QUALITY.md @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:review-a-pixel-sprite-as-a-flat-1x-silhouette-with-blind-dual-review provenance names 'tolgrim arch pixelai tools'
- uses [PixelAI inspect and animation-check](../verifier/pixelai-inspect-and-animation-check.md) (`verifier:pixelai-inspect-and-animation-check`): read in tolgrim-arch/pixelai-tools at a7d04dde88a6: CHANGELOG.md names 'pixelai inspect'

## Linked from

- [PixelAI agent benchmark corpus](../verifier/pixelai-agent-benchmark-corpus.md) (`verifier:pixelai-agent-benchmark-corpus`) verifies this
