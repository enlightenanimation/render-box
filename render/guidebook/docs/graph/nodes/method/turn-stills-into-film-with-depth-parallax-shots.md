# Turn stills into film with depth-parallax shots

Method · `method:turn-stills-into-film-with-depth-parallax-shots`

Make a film from stills that is not a slideshow: upscale and depth-map each still, cut a beat-grid animatic, render WebGL depth-parallax camera moves, then grade, finish and run flash and loudness checks.

- Source: https://github.com/austinz21/cinematic-skills/blob/0e5b3fe575740cd022d9ffdec7b7568684c885a5/skills/still-to-film/SKILL.md
- Licence: MIT
- First published 2026-11-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/AustinZ21/cinematic-skills)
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

- part of [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`): method:turn-stills-into-film-with-depth-parallax-shots provenance names 'austinz21 cinematic skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:turn-stills-into-film-with-depth-parallax-shots method names 'hyperframes'
- uses [Direct shots with explicit camera instructions, not adjectives](direct-shots-with-explicit-camera-instructions-not-adjectives.md) (`method:direct-shots-with-explicit-camera-instructions-not-adjectives`): read in austinz21/cinematic-skills at 0e5b3fe57574: skills/still-to-film/SKILL.md names 'camera language'
