# Gate every Blender asset with numbers, then pictures

Method · `method:gate-every-blender-asset-with-numbers-then-pictures`

Never trust a generated or edited mesh: run a scripted check under a target profile, fix every error, accept warnings with reasons, then look at random-colour and wireframe review shots.

- Source: https://github.com/el4cteo/blender-skills/blob/6a3a46fe136f07a00f27ac961d6cb3762057e7a0/skills/blender-asset-qa/SKILL.md
- Licence: MIT
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/EL4CTEO/blender-skills)
- Also called: asset qa, blender review shots, mesh review
- 'asset qa' also names, in rank order: `verifier:kiln-asset-delivery-qa`

## When to use

Before calling any Blender modelling, export or delivery task done.

## Decide

Choose the profile by destination: game, render (lenient), print (watertight), Roblox (triangle cap, watertight, no n-gons, four influences).

## Inputs

The asset's objects passed together, target profile.

## Method

Run the check; map each finding to its fix (delete hidden duplicates or offset 2-5 mm, snap floating islands, recalc normals, fill holes, merge by distance, apply transforms); re-run until pass; render random-colour shots so detached pieces stand out and wire shots for topology; report triangles per object, fixes and accepted warnings.

## Expected artifact

A passing JSON report and review PNGs.

## Check

Report shows pass: true and the review sheet shows no detached or flipped parts.

## Failure clue

Passing numbers on objects checked one at a time, which hides contact between parts.

## Provenance

el4cteo/blender-skills skills/blender-asset-qa/SKILL.md

## Links

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`): method:gate-every-blender-asset-with-numbers-then-pictures provenance names 'el4cteo blender skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [blender](../tool/blender.md) (`tool:blender`): method:gate-every-blender-asset-with-numbers-then-pictures trigger names 'blender'

## Linked from

- [Run bpy passes under an OK/FAIL sentinel with a numbers-first verify ladder](run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder.md) (`method:run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder`) alternative to this
