# Animate a sprite-stack character with a two-bone IK walk rig

Method · `method:animate-a-sprite-stack-character-with-a-two-bone-ik-walk-rig`

Cut a pseudo-3D sprite-stack character into small part stacks and limb discs, drive them with a distance-based step clock and two-bone leg IK, then capture a seamless loop deterministically.

- Source: https://github.com/loktar00/sprite-stack-animation/blob/db7b2bb10ddc41c0d5c9539015062a24c3b1ac30/skills/animated-sprite-stacks/SKILL.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/loktar00/sprite-stack-animation)
- Also called: IK sprite stack, animated sprite stacking, pseudo-3D pixel character, sprite stack walk

## When to use

Someone wants a sprite-stacked character or object that walks or moves, or a looping GIF/MP4 of one.

## Decide

Copy the runnable template and edit only the character file; tune rig numbers against the art rather than writing a renderer.

## Inputs

Character description, materials (shade, side, top tones), part sizes, rig lengths.

## Method

Define 5-8 three-tone materials and part stacks; build slice strips and inspect the sheet; set thigh+shin slightly longer than hip-to-ankle, stride about 1.3x leg, duty 0.6, lift and bob; place stacks on bones with torso slices blended between hip and shoulder angles; capture frames and encode.

## Expected artifact

Slice-strip sheet PNG, a live canvas page, and a looping GIF or MP4.

## Check

Look at captured stills at several angles; feet stay planted during stance; first and last frames join without a jump.

## Failure clue

Tops not lighter than sides so the form does not read; feet slide when stride disagrees with the step clock.

## Provenance

loktar00/sprite-stack-animation skills/animated-sprite-stacks/SKILL.md and docs/TUTORIAL.md

## Links

- part of [sprite-stack-animation](../repo/loktar00--sprite-stack-animation.md) (`repo:loktar00/sprite-stack-animation`): method:animate-a-sprite-stack-character-with-a-two-bone-ik-walk-rig provenance names 'loktar00 sprite stack animation'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in loktar00/sprite-stack-animation at db7b2bb10ddc: docs/TUTORIAL.md names 'ffmpeg'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in loktar00/sprite-stack-animation at db7b2bb10ddc: docs/TUTORIAL.md names 'playwright'
