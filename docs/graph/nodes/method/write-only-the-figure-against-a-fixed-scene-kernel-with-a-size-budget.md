# Write only the figure against a fixed scene kernel with a size budget

Method · `method:write-only-the-figure-against-a-fixed-scene-kernel-with-a-size-budget`

Ship a frozen kernel (camera, lights, shadows, motion loop, pointer) and page; the agent writes one small scene file within a budget set by the target size (hero, card, mini), from a one-line concept, and builds, validates and looks at it headless.

- Source: https://github.com/educlopez/diorama/blob/96ae64bcc77a6b37c865dccdc21a30088a96be76/skills/diorama/SKILL.md
- First published 2026-10-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/educlopez/diorama)
- Also called: diorama, empty state illustration, fixed kernel, isometric illustration, toy town
- 'diorama' also names, in rank order: `repo:leduardo99/diorama`, `repo:sloemo01/diorama`, `repo:educlopez/diorama`
- 'isometric illustration' also names, in rank order: `style:isometric-and-miniature`, `method:explain-a-concept-as-a-crafted-isometric-physical-object`, `style:isometric-and-miniature/isometric-tech-illustration`
- 'toy town' also names, in rank order: `style:isometric-and-miniature`

## When to use

An agent must make many small animated illustrations of consistent quality and style.

## Decide

Fix everything shared in a kernel the agent may not edit; let the agent write only the subject; let size decide primitive count, line count and number of motion loops.

## Inputs

Size tier; one-line concept (place, what moves, what the pointer does, theme); the kernel's helpers; example figures as the bar.

## Method

Pick the size, which sets parts, lines and motion budget. Write the concept in one line ending with the theme, choosing the place from the product's world. Write the figure file using kernel helpers only. Build the single HTML file, run the validator, then the headless look that saves a still, several loop moments and the pointer answer. Fix and repeat. Hand over the file with the concept, the still moment and how to switch theme.

## Expected artifact

One self-contained HTML file with an animated SVG, canvas pixel or Three.js scene.

## Check

Validator passes; look sheet shows motion, pointer response and a readable still; line count within the budget.

## Failure clue

Agent editing or pasting a modified kernel; scenes copied from examples rather than the product; a hero-sized scene crammed into a mini slot.

## Provenance

educlopez/diorama skills/diorama/SKILL.md, diorama-pixel, diorama-dither, diorama-worlds @96ae64bc

## Links

- part of [diorama](../repo/educlopez--diorama.md) (`repo:educlopez/diorama`): method:write-only-the-figure-against-a-fixed-scene-kernel-with-a-size-budget provenance names 'educlopez diorama'
- uses [HTML](../format/html.md) (`format:html`): method:write-only-the-figure-against-a-fixed-scene-kernel-with-a-size-budget method names 'html'
- uses [SVG](../format/svg.md) (`format:svg`): method:write-only-the-figure-against-a-fixed-scene-kernel-with-a-size-budget expected_artifact names 'svg'
- uses [Diorama headless look and world check](../verifier/diorama-headless-look-and-world-check.md) (`verifier:diorama-headless-look-and-world-check`): verifier:diorama-headless-look-and-world-check locator names 'diorama'
