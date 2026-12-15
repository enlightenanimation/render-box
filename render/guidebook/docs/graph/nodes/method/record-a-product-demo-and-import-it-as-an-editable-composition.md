# Record a product demo and import it as an editable composition

Method · `method:record-a-product-demo-and-import-it-as-an-editable-composition`

Capture real UI interactions with a canvas-capture recorder, then import the take as an editable composition whose cursor moves are keyframes that can be retimed.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/.agents/skills/product-recording/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: cursor keyframes, product demo video, screen recording to composition
- 'product demo video' also names, in rank order: `method:pick-a-video-production-route-per-asset-with-real-ui-capture`

## When to use

You need a product walkthrough video that can be edited after recording.

## Decide

Record the UI once; edit timing and cursor in the composition rather than re-recording.

## Inputs

The app in a prepared state; a recording extension.

## Method

Prepare the UI, record the take, import it with the CLI into the project as a composition with cursor keyframes, then retime, zoom and annotate in code.

## Expected artifact

An editable composition and rendered demo video.

## Check

Scrub the composition: cursor path matches clicks; render and review.

## Failure clue

Cursor drift after retiming; take recorded at a different viewport than the composition.

## Provenance

remotion-dev/remotion .agents/skills/product-recording/SKILL.md; import-canvas-capture/SKILL.md

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:record-a-product-demo-and-import-it-as-an-editable-composition provenance names 'remotion dev remotion'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:record-a-product-demo-and-import-it-as-an-editable-composition provenance names 'remotion'
