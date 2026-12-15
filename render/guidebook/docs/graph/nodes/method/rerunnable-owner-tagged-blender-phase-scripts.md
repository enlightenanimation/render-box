# Re-runnable owner-tagged Blender phase scripts

Method · `method:rerunnable-owner-tagged-blender-phase-scripts`

Build an asset as numbered bpy phase scripts that each open the master .blend, delete only objects tagged as theirs, rebuild them and save, so any phase can rerun without losing earlier phases or hand edits.

- Source: https://github.com/majidmanzarpour/blender-game-skills/blob/f5a1a73aad4a75911185df76dcafd60b1a506c6d/README.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/blender-game-skills)
- Also called: idempotent bpy, phase scripts, rerunnable blender build

## When to use

Code-driven modelling in Blender across many iterations and agent sessions.

## Decide

Tag every object a phase creates with an owner property; never touch untagged objects; one coordinate convention (metres, Z up, subject faces -Y, origin at ground contact).

## Inputs

A master .blend, a phase name, measured constants from the brief.

## Method

Copy the template to build/NN_phase.py; fill build(); run it headless with the master path; it opens, removes its own tagged objects, rebuilds, saves without .blend1 backups.

## Expected artifact

A master file whose content per phase can be regenerated deterministically.

## Check

Running a phase twice yields the same object set; untagged objects survive.

## Failure clue

Duplicates with .001 names after a rerun; manual edits erased by a phase.

## Provenance

https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/assets/build_template.py)

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`): method:rerunnable-owner-tagged-blender-phase-scripts provenance names 'majidmanzarpour blender game skills'
- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): read in roam-game-org/road-machiners at 29f6415f67c2: game/.claude/skills/blender-image-to-3d/assets/build_template.py
- uses [blender](../tool/blender.md) (`tool:blender`): method:rerunnable-owner-tagged-blender-phase-scripts trigger names 'blender'
