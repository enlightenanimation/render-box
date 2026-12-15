# Time game animation phases and locomotion cycles in frames

Method · `method:time-game-animation-phases-and-locomotion-cycles-in-frames`

Key game animation by frame budgets: attacks as anticipation 4-8, action 2-4, follow-through 4-8, recovery 8-16 frames at 30 fps; walks as contact, down, passing, up keys over a 24-frame cycle (16 for brisk); then validate the loop and push an NLA strip.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/animation/SKILL.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: animation frame budget, anticipation action recovery, combat timing, walk cycle
- 'walk cycle' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:time-pixel-sprite-actions-with-anticipation-strike-recovery-keys`

## When to use

A rig needs game-ready locomotion or combat clips.

## Decide

Make the action phase the shortest and spend frames on anticipation; snap impacts for game feel, smooth them for cinematics.

## Inputs

A rigged character, clip list, frame rate.

## Method

Block key poses, breakdown, spline, polish. For a walk place contact (heel strike, hips neutral), down (hips lowest), passing (hips rising) and up (hips highest) keys at frames 0/3/6/9 and mirror at 12-21. For hits give 2-4 frames of impact pose and 8-12 of stagger. Check the cycle loops seamlessly, store it as an NLA strip and export.

## Expected artifact

Named AN_ clips that loop or play once at the stated frame counts.

## Check

Scrub the loop seam and play the clip at speed; compare frame counts with the table.

## Failure clue

A floaty hit usually has too long an action phase or no anticipation.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/animation/references/combat-animation.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/animation/references/walk-cycle.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:time-game-animation-phases-and-locomotion-cycles-in-frames provenance names 'arjun988 blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:time-game-animation-phases-and-locomotion-cycles-in-frames provenance names 'blender'
