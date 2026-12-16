# Split explainer elements between code-built and generated

Method · `method:split-explainer-elements-between-code-and-image-generation`

Decide per element whether to build it in code (characters needing posable parts, exact text, UI, gauges) or generate it with an image model (textures, backdrops, props), so text stays exact and characters stay identical across frames.

- Source: https://github.com/0xs4n4tg/papercut-explainer/blob/8d791944453f4e4b2d79322016762464173b1829/skills/papercut-explainer/references/asset-prompts.md
- First published 2026-10-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/0xS4N4TG/papercut-explainer)
- Also called: asset prompts, build vs generate, papercut assets

## When to use

An explainer mixes characters, text, UI and decorative art and some could come from an image model.

## Decide

Anything animated by parts, containing exact text, or recurring across frames is code; static decorative surfaces may be generated.

## Inputs

Element list from the storyboard.

## Method

1) List every element. 2) Mark code if it needs posable parts, exact text, animation or identity across frames. 3) Otherwise generate with the style prompt block. 4) Import generated art as flat layers.

## Expected artifact

An element table and the asset set.

## Check

No generated text in frames; characters match across scenes.

## Failure clue

Generated characters drifting between scenes; misspelled generated labels.

## Provenance

0xs4n4tg/papercut-explainer skills/papercut-explainer/references/asset-prompts.md

## Links

- part of [papercut-explainer](../repo/0xs4n4tg--papercut-explainer.md) (`repo:0xs4n4tg/papercut-explainer`): method:split-explainer-elements-between-code-and-image-generation provenance names '0xs4n4tg papercut explainer'
