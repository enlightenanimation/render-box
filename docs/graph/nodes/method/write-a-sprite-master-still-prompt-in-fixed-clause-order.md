# Write a sprite master-still prompt in fixed clause order

Method · `method:write-a-sprite-master-still-prompt-in-fixed-clause-order`

Image prompt recipe for one approved game-character master: square canvas, finish line, optional pixel finish, text bans with one allowed mark, positional reference roles; pad and normalise after generation.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dsprite/references/prompt-rules.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: game character still prompt, hd 2d sprite prompt, sprite master prompt

## When to use

A 2D game needs a character or prop whose identity later drives every animation clip.

## Decide

Ask for one square image and normalise framing afterwards; never ask the image model for a pixel grid.

## Inputs

Character brief, style (HD default or pixel on request), reference images in a known order.

## Method

1) One square image. 2) Style line as the finish. 3) Pixel finish clause only when pixel art is asked. 4) Ban text, logos, UI, borders, grids; whitelist a single design mark if needed. 5) Name each attached image's role by position (first = identity, second = approved style). 6) Save the prompt, inspect returned pixels, pad to the working canvas.

## Expected artifact

One approved master PNG plus its saved prompt.

## Check

Visual approval of identity; no stray glyphs; silhouette readable at game size.

## Failure clue

Model renders a grid or sheet, adds letters on banners, or blends identity from the wrong reference.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dsprite/references/prompt-rules.md

## Links

- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:write-a-sprite-master-still-prompt-in-fixed-clause-order provenance names '0x0funky agent sprite forge'

## Linked from

- [Draw game art as text specs that scripts render and check](draw-game-art-as-text-specs-rendered-and-checked-by-scripts.md) (`method:draw-game-art-as-text-specs-rendered-and-checked-by-scripts`) alternative to this
