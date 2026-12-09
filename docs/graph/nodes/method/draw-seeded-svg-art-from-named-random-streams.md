# Draw seeded SVG art from named random streams

Method · `method:draw-seeded-svg-art-from-named-random-streams`

Write generative artwork as a function returning SVG from width, height, seed, control values and named random streams, never time or Math.random, with escaped text and a render time limit.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/generative-art/skills/gen-art/SKILL.md
- Also called: generative art, plotter art, seeded random, svg program

## When to use

Original vector artwork or an asset set is needed from a brief.

## Decide

The program is the art; controls belong to the brief.

## Inputs

project.json (id, seed, formats, controls, assets), brief.

## Method

Write artwork.js returning SVG children; use rng(name) per element family; escape user text via the helper; keep render under five seconds; export SVG/PNG per format.

## Expected artifact

SVG and PNG per declared format plus source.

## Check

Same seed gives identical bytes; every format renders.

## Failure clue

Non-reproducible output from Math.random, unescaped & in text.

## Provenance

github.com/autonomous-ai/openharness store/agents/generative-art

## Links

- implements [SVG](../format/svg.md) (`format:svg`): method:draw-seeded-svg-art-from-named-random-streams summary names 'svg'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:draw-seeded-svg-art-from-named-random-streams provenance names 'autonomous ai openharness'
