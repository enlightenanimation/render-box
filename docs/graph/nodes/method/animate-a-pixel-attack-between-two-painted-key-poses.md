# Animate a pixel attack between two painted key poses

Method · `method:animate-a-pixel-attack-between-two-painted-key-poses`

Pad the sprite canvas for the move, paint two key poses (wind-up and hit, or aim and recoil), animate between them, scrub stray effects, add a swing trail or muzzle flash, and time the sheet around a hit frame.

- Source: https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-anim/SKILL.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/lexingel/pixellab-game-art)
- Also called: key pose animation, pixel attack animation, pixellab animate

## When to use

A game sprite needs an attack or skill animation from one still.

## Decide

Canvas by move: room above for overhead swings, room in front for thrusts and shots (cheaper); same frame count for every move of a character.

## Inputs

Sprite PNG; move description; frame count; facing.

## Method

1) Pick the cheapest canvas that fits and record the pad offset. 2) Edit the sprite into wind-up and hit poses. 3) Animate between them with first and last frames fixed. 4) Run flash checks and scrub stray effects. 5) Add a crescent trail or a muzzle flash VFX. 6) Build the sheet with light, heavy or custom timing and a hit frame; preview as GIF.

## Expected artifact

A sprite sheet and preview GIF with timing.

## Check

Frames stay on the padded canvas; the hit frame shows contact; no stray flashes.

## Failure clue

Too little canvas, so weapons clip; generic orange flashes for energy weapons.

## Provenance

https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-anim/SKILL.md

## Links

- alternative to [Animate a sprite character as one image-to-video clip per action from one master](animate-a-sprite-character-one-i2v-clip-per-action-from-one-master.md) (`method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master`): two painted key poses bound the in-betweens
- part of [pixellab-game-art](../repo/lexingel--pixellab-game-art.md) (`repo:lexingel/pixellab-game-art`): method:animate-a-pixel-attack-between-two-painted-key-poses provenance names 'lexingel pixellab game art'
