# Match a reference image in Blender by written analysis and screenshot convergence

Method · `method:match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence`

Before any scene edit, fill a reference analysis (subject, proportions, camera, lights, hex palette, materials, must-have features, gap table); match the camera first, then masses, panel breaks, materials, lights; compare screenshots and fix a gap list for at most three passes.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/reference-image-match.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: recreate from photo, reference analysis template, reference image match, visual convergence loop

## When to use

The user attaches a photo, concept or render and asks for a Blender result that looks like it.

## Decide

Aim for iterative visual similarity, not pixel identity; upgrade an existing .blend in place rather than rebuilding.

## Inputs

Reference image, optional existing .blend, target use (game hero, cinematic).

## Method

Write the analysis: type, forward axis, size estimate in metres, 3-5 primary masses with proportion percentages, camera angle, lens feel and subject fill, key/fill/rim lights, 5-8 hex colours by role, roughness ranges, a checklist of hero features and a P0/P1/P2 gap table against the current scene. Set a CAM_ camera with a target empty to the reference framing first. Block silhouette and proportions, then tier-2 panel breaks, then greebles. Keep emissive lights on their own materials so animating them never brightens shared hull materials. Capture a viewport or render from the hero camera, rate each category, turn every miss into one fix, repeat up to three times.

## Expected artifact

A hero-camera render beside the reference and a written list of remaining gaps.

## Check

Visual-match checklist: at least 8 of 10 categories rated match or close.

## Failure clue

Wrong framing makes every later pass look wrong; a blown-white hull usually means an animated shared material.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/reference-image-match.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/reference-analysis-template.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence provenance names 'arjun988 blender skills'
- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): read in arjun988/blender-skills at 904f095d8f36: .claude/skills/references/reference-analysis-template.md names 'blender'
- uses [blender](../tool/blender.md) (`tool:blender`): method:match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence trigger names 'blender'

## Linked from

- [Blender reference visual-match checklist (8 of 10 categories)](../verifier/blender-reference-visual-match-checklist.md) (`verifier:blender-reference-visual-match-checklist`) verifies this
