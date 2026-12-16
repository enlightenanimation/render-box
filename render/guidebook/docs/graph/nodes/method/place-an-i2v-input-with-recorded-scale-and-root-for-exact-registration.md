# Place an image-to-video input with recorded scale and root for exact registration

Method · `method:place-an-i2v-input-with-recorded-scale-and-root-for-exact-registration`

Put the master on the provider canvas at a recorded integer scale and root, pick a key colour absent from the master, state a numeric work region, and undo the placement exactly when registering returned frames.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/video2dsprite/references/prompt-rules.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: i2v input prep, registration by construction, work region prompt

## When to use

Generated motion clips must line up pixel-exactly with the master for game frames.

## Decide

Registration by construction: store the placement numbers with the job instead of estimating alignment afterwards.

## Inputs

Master PNG, provider canvas size, action timeline template.

## Method

1) Compute canvas placement (integer NEAREST scale for pixel art) and root point. 2) Choose a key colour the master never uses. 3) Write prompt lines in order: identity, locked camera, flat key, numeric work region, timeline. 4) Save placement to a job record; keep a review guide image locally, never send it. 5) Lint the prompt. 6) On return, invert the placement to register frames.

## Expected artifact

input.png, prompt.txt, registration job JSON, registered frames.

## Check

Registered frame root stays on the recorded root; prompt lint passes; key colour absent from master.

## Failure clue

Key colour present in the costume; drift because placement was guessed; provider rescaling ignored.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/video2dsprite/references/prompt-rules.md

## Links

- part of [Animate a sprite character as one image-to-video clip per action from one master](animate-a-sprite-character-one-i2v-clip-per-action-from-one-master.md) (`method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master`): read in 0x0funky/agent-sprite-forge at 7c9266a681eb: skills/video2dsprite/references/prompt-rules.md
- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:place-an-i2v-input-with-recorded-scale-and-root-for-exact-registration provenance names '0x0funky agent sprite forge'
