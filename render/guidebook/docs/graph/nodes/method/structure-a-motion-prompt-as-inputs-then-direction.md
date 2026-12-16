# Structure a motion prompt as inputs, then direction

Method · `method:structure-a-motion-prompt-as-inputs-then-direction`

Write a reusable motion-design prompt with an inputs block that makes the agent ask for the user's real material first (states, product name, accent, own clips, a licensed song near a given BPM) and a direction block of hard visual rules.

- Source: https://github.com/charlie947/motion-graphics-skills/blob/229022ebca76972e119e36ada23a1648d51665ab/skills/motion-prompt-writer/SKILL.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/charlie947/motion-graphics-skills)
- Also called: inputs direction prompt, motion prompt template

## When to use

A code-video agent should produce a high-end motion piece from the user's own assets rather than placeholders.

## Decide

Ask for inputs before building; state one visual language (one shape that never cuts, one accent, one sans, real footage only).

## Inputs

UI states or moments, accent colour, real clips, music with a clear tempo or drop.

## Method

1) Inputs block listing exactly what to ask for. 2) Direction block: motion language, cuts, type, colour, pacing to the beat. 3) Agent asks, then builds the HTML/JS film and renders it to MP4.

## Expected artifact

A rendered motion film cut to the provided track using only supplied material.

## Check

No placeholder imagery appears; cuts land on beats; a single accent colour across the film.

## Failure clue

Agent invents assets instead of asking; multiple competing visual languages.

## Provenance

joeseesun/opus-video-prompts prompts/15-ui-morph-loop.md and prompts/16-high-end-product-video.md @7977c807

## Links

- part of [motion-graphics-skills](../repo/charlie947--motion-graphics-skills.md) (`repo:charlie947/motion-graphics-skills`): graph-locators.json: definition read in charlie947/motion-graphics-skills at 229022ebca76972e119e36ada23a1648d51665ab, skills/motion-prompt-writer/SKILL.md
- part of [opus-video-prompts](../repo/joeseesun--opus-video-prompts.md) (`repo:joeseesun/opus-video-prompts`): method:structure-a-motion-prompt-as-inputs-then-direction provenance names 'joeseesun opus video prompts'

## Linked from

- [Write an eight-part motion prompt: brief plus scene](write-an-eight-part-motion-prompt-brief-plus-scene.md) (`method:write-an-eight-part-motion-prompt-brief-plus-scene`) alternative to this
