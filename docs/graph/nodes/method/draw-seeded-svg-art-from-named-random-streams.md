# Draw seeded SVG art from named random streams

Method · `method:draw-seeded-svg-art-from-named-random-streams`

Write generative artwork as a function returning SVG from width, height, seed, control values and named random streams, never time or Math.random, with escaped text and a render time limit.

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

- alternative to [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`): SVG authoring studio with user controls and formats
- implements [SVG](../format/svg.md) (`format:svg`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
