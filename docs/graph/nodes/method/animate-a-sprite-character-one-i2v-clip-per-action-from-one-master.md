# Animate a sprite character as one image-to-video clip per action from one master

Method · `method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master`

Build a whole sprite set by generating each action as its own image-to-video clip from the same approved still, with a repeated long identity recap, a facing lock, start/end pose pinned to the still, and a flat key backdrop.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/video2dsprite/references/motion-prompts.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: i2v sprite animation, sprite set from master still, video to sprite

## When to use

A 2D character needs idle, walk, attack and other actions that stay on-model.

## Decide

Video model supplies motion only; identity and geometry come from the master; one action per clip; fixes are appended sentences, not rewrites.

## Inputs

Approved master still, its long identity recap, action list, facing, key colour.

## Method

1) Template: same <identity recap>, facing <side> the whole time and never turning, <one action>; clip starts and ends in the still's pose. 2) Add the action's negatives and any fix clauses from rejected takes. 3) Close with locked camera, flat key backdrop for the whole shot, and keep the still's style, palette and proportions. 4) Avoid weak words (tiny, slow) and in-clip FX. 5) Gate each take, then key, register to the master, pick loops and package frames.

## Expected artifact

Per-action clips and keyed, registered frame sets with engine metadata.

## Check

Facing never flips; first and last frames match the still; key is uniform; loop seam invisible.

## Failure clue

Character turns around, redesigns between actions, or dust/spark FX break the key.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/video2dsprite/references/motion-prompts.md

## Links

- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master provenance names '0x0funky agent sprite forge'

## Linked from

- [Animate a pixel attack between two painted key poses](animate-a-pixel-attack-between-two-painted-key-poses.md) (`method:animate-a-pixel-attack-between-two-painted-key-poses`) alternative to this
- [Place an image-to-video input with recorded scale and root for exact registration](place-an-i2v-input-with-recorded-scale-and-root-for-exact-registration.md) (`method:place-an-i2v-input-with-recorded-scale-and-root-for-exact-registration`) part of this
- [Prompt an image model for a registered sprite animation sheet](prompt-an-image-model-for-a-registered-sprite-animation-sheet.md) (`method:prompt-an-image-model-for-a-registered-sprite-animation-sheet`) alternative to this
- [Route sprite requests to a generated master or a deterministic renderer](route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer.md) (`method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`) alternative to this
- [Sprite Forge QA envelope and negative fixtures](../verifier/sprite-forge-qa-envelope-with-negative-fixtures.md) (`verifier:sprite-forge-qa-envelope-with-negative-fixtures`) verifies this
