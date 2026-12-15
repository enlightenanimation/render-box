# Author pixel VFX as a JSON effect spec rendered to palette-locked sheets

Method · `method:author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets`

The model writes an effect as JSON layers on a tick timeline (shapes, particles, noise, trails, bolts, fire, smoke, water) mapped to palette ramps; scripts simulate, quantize, clean and audit into sprite sheets.

- Source: https://github.com/HoangLong256/spritefx/blob/e5867cc05f6e1dc6207b8e1c3c65cef75e6ba51a/SKILL.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/HoangLong256/spritefx)
- Also called: effect sprite sheet, explosion sprite, flipbook, pixel vfx
- 'flipbook' also names, in rank order: `style:hand-drawn-sketch-and-doodle`
- 'pixel vfx' also names, in rank order: `method:draft-render-look-refine-a-code-drawn-pixel-effect`, `repo:hoanglong256/spritefx`

## When to use

A game needs a pixel effect (impact, fire loop, magic) as a sheet.

## Decide

Never paint a frame; every change goes into the spec; fix faults in the spec, not by loosening thresholds.

## Inputs

Effect description, palette ramp, size and frame count.

## Method

Choose phases on the tick clock; add layers with value-to-ramp curves; render; quantize to the palette; clean pixels; run audits; iterate the spec.

## Expected artifact

Palette-locked effect sheet and metadata.

## Check

Audit suite passes without threshold changes.

## Failure clue

Per-pixel colour choices instead of ramps; loosened audit thresholds.

## Provenance

HoangLong256/spritefx SKILL.md

## Links

- alternative to [Make a pixel explosion sprite sheet and relight the background](make-a-pixel-explosion-sprite-sheet-and-relight-the-background.md) (`method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background`): procedural spec instead of generated frames
- part of [spritefx](../repo/hoanglong256--spritefx.md) (`repo:hoanglong256/spritefx`): method:author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets provenance names 'hoanglong256 spritefx'
- verifies [spritefx output checks](../verifier/spritefx-checks.md) (`verifier:spritefx-checks`): verifier:spritefx-checks summary names 'pixel vfx'
