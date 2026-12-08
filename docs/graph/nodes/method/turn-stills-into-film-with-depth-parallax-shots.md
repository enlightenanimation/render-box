# Turn stills into film with depth-parallax shots

Method · `method:turn-stills-into-film-with-depth-parallax-shots`

Make a film from stills that is not a slideshow: upscale and depth-map each still, cut a beat-grid animatic, render WebGL depth-parallax camera moves, then grade, finish and run flash and loudness checks.

- Source: https://github.com/austinz21/cinematic-skills/blob/main/skills/still-to-film/SKILL.md
- Licence: MIT
- Also called: 2.5d parallax, ken burns better, stills to film

## When to use

A trailer or short must be made from AI images or photos.

## Decide

One main camera move per shot planned first; tempo sets the edit grid.

## Inputs

Stills, music, aspect, fps, length.

## Method

1) Fix delivery and beat grid. 2) Plates: 4x upscale and depth map per still. 3) Animatic on the grid. 4) Parallax shots in HyperFrames with in-frame motion. 5) Optional Blender inserts. 6) Per-shot grade and film finish. 7) Flash and loudness QA.

## Expected artifact

A finished film file and contact sheets.

## Check

QA for flashes and loudness; shots show parallax, not zoom only.

## Failure clue

Stretching at depth edges; every shot is a slow zoom.

## Provenance

austinz21/cinematic-skills skills/still-to-film/SKILL.md

## Links

- part of [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
- uses [Direct shots with explicit camera instructions, not adjectives](direct-shots-with-explicit-camera-instructions-not-adjectives.md) (`method:direct-shots-with-explicit-camera-instructions-not-adjectives`)
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`)
