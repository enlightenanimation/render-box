# Draft, render, look and refine a code-drawn pixel effect

Method · `method:draft-render-look-refine-a-code-drawn-pixel-effect`

Search the catalogue first; otherwise write the effect as code drawing colour and additive light buffers, render a contact sheet, look at it, and refine until it reads hand-animated.

- Source: https://github.com/winkidney/pixelfx-godot/blob/88eeaaf3033987843265eb81f6061510c0dd664d/skills/pixelfx/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub (a fork)) · [source](https://api.github.com/repos/winkidney/pixelfx-godot)
- Also called: pixel vfx, pixelfx, sprite effect loop
- 'pixel vfx' also names, in rank order: `method:author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets`, `repo:hoanglong256/spritefx`
- 'pixelfx' also names, in rank order: `repo:patch-gg/pixelfx`

## When to use

A game needs a pixel-art VFX or sprite animation.

## Decide

Reuse and recolor an existing effect when options cover it; write new code only when none fits.

## Inputs

effect request, palette ramp, size, references

## Method

List matching effects and render candidates; tune palette, seed and options; for a new effect draft one file, render its contact sheet, open the image, compare with references, refine timing (wind-up, contact freeze, recovery) and shape; bake to sprite sheet or engine frames.

## Expected artifact

effect source, contact sheet, sprite sheet

## Check

Contact sheet reviewed by eye against references after each change.

## Failure clue

One-shot prompts producing mediocre effects; no contact sheet ever opened.

## Provenance

https://github.com/winkidney/pixelfx-godot@88eeaaf30339 skills/pixelfx/SKILL.md; upstream patch-gg/pixelfx

## Links

- alternative to [Grade agent-built effects from filmstrips with a second agent](grade-agent-built-vfx-from-filmstrips.md) (`method:grade-agent-built-vfx-from-filmstrips`): both judge agent-made effects from rendered frame strips
- part of [pixelfx](../repo/patch-gg--pixelfx.md) (`repo:patch-gg/pixelfx`): method:draft-render-look-refine-a-code-drawn-pixel-effect provenance names 'patch gg pixelfx'
- part of [pixelfx-godot](../repo/winkidney--pixelfx-godot.md) (`repo:winkidney/pixelfx-godot`): method:draft-render-look-refine-a-code-drawn-pixel-effect provenance names 'winkidney pixelfx godot'
- uses [PNG](../format/png.md) (`format:png`): read in patch-gg/pixelfx at 5294518ce7c7: docs/AUTHORING.md names 'png'

## Linked from

- [Draw a pixel VFX once from a brief as shade maps plus a glow layer](draw-a-pixel-vfx-once-from-a-brief-as-shade-maps-plus-a-glow-layer.md) (`method:draw-a-pixel-vfx-once-from-a-brief-as-shade-maps-plus-a-glow-layer`) alternative to this
