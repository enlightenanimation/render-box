# Simulate a hero path and search anchors to fit the storyboard

Method · `method:simulate-a-hero-path-and-search-anchors-to-fit-the-storyboard`

Generate a swinging or flying hero's motion with a physics simulation (gravity, drag, inextensible rope) and search anchor timings until the path threads the planned street, then drive the hero by a path empty with per-frame offsets.

- Source: https://github.com/mromidev/claude-blender-skills/blob/567116bf3514ce0e469c2cb5cb04fa974fca217a/README.md
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/mromidev/claude-blender-skills)
- Also called: fpv drone path, physics path, web swing simulation

## When to use

A hero move must look physically caused rather than hand-keyed.

## Decide

Search simulation parameters against the storyboard's route instead of keying curves; key path offset per frame for real speed.

## Inputs

Storyboard anchors and timings, city layout.

## Method

Simulate the move; score the path against street clearance; adjust anchor times; convert to a path curve plus empty on Follow Path; parent the hero; add chase camera with handheld shake; derive sound from the 3D motion.

## Expected artifact

Path curve and empty animation matching the storyboard timings.

## Check

Clay preview from the chase camera shows no clipping and continuous momentum.

## Failure clue

Linear speed along the path; direction changes with no web pull or kick.

## Provenance

https://github.com/mromidev/claude-blender-skills (skills/blender-film/SKILL.md)

## Links

- part of [claude-blender-skills](../repo/mromidev--claude-blender-skills.md) (`repo:mromidev/claude-blender-skills`): method:simulate-a-hero-path-and-search-anchors-to-fit-the-storyboard provenance names 'mromidev claude blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:simulate-a-hero-path-and-search-anchors-to-fit-the-storyboard provenance names 'blender'
