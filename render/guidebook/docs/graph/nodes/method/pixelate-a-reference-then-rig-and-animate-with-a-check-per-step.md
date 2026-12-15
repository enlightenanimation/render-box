# Pixelate a reference, then rig and animate with a check per step

Method · `method:pixelate-a-reference-then-rig-and-animate-with-a-check-per-step`

Make pixel sprites from a real reference image rather than from imagination: remove background, trim, quantise with optional dither, clean strays and edges, outline with lit and shade colours, bind bones to painted regions, pose and animate, saving and showing a PNG or GIF for the user after each step.

- Source: https://github.com/mankidev/codixel/blob/604a9dcbcc4e386bc48188b5f7f49099f5d04db7/SKILL.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/mankidev/codixel)
- Also called: codixel, pixel sprite rig bones, reference to pixel art
- 'codixel' also names, in rank order: `repo:mankidev/codixel`

## When to use

The user wants pixel art of a complex subject (character, creature, prop).

## Decide

Ask for a reference image first; keep the user in control at every step.

## Inputs

Reference PNG, target size, palette or colour count.

## Method

Load; remove plain background with tolerance and erode; trim; quantise (full size, then mode-resize); clean single pixels at low tolerance after dither; smooth the silhouette per part; rim light then selective outline; define bones and paint regions; pose; export frames and gif; show each result.

## Expected artifact

Sprite PNGs, animation GIF, rig definition.

## Check

Edge check reports no nubs, strips or holes; user approves each step.

## Failure clue

Averaging resize blurs eyes into grey; joint coordinates off by one after outlining.

## Provenance

mankidev/codixel SKILL.md

## Links

- alternative to [Design with an image model, then interpret into pixels](design-with-an-image-model-then-interpret-into-pixels.md) (`method:design-with-an-image-model-then-interpret-into-pixels`): starts from any real reference and adds bone rigging and a user check after every step
- part of [Codixel](../repo/mankidev--codixel.md) (`repo:mankidev/codixel`): method:pixelate-a-reference-then-rig-and-animate-with-a-check-per-step provenance names 'mankidev codixel'
