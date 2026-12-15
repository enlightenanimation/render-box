# Write an image prompt as a structured spec with cutout backgrounds

Method · `method:write-an-image-prompt-as-a-structured-spec-with-cutout-backgrounds`

Agent image prompts follow a contract of required fields (subject, scene, composition, style, lighting, colour, text, output) with specificity rules; cutout assets are generated on pure black for reflective subjects and pure white for dark ones.

- Source: https://github.com/lidge-ai/ima2-gen/blob/37592256f03469cb8ee1065ebca2764ef20a125b/skills/ima2/SKILL.md
- First published 2026-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/lidge-ai/ima2-gen)
- Also called: cutout asset, gpt image 2 prompt, image prompt spec

## When to use

An agent must generate images or frontend assets with a model such as GPT Image.

## Decide

Background colour by subject material or the known destination colour; no checkerboard or floor plane; structurally different directions via multimode, variations via candidates.

## Inputs

Intent, references, target size and quality.

## Method

Fill the required spec fields; apply anti-pattern rules; pick size and quality; for cutouts set the background by material; generate N candidates; iterate by editing one field at a time; for icons trace the cutout to SVG.

## Expected artifact

Image files with their prompt, settings and parent kept for comparison.

## Check

Candidates compared side by side; cutouts key cleanly with no halo.

## Failure clue

Checkerboard 'transparency' painted into the image; vague prompts with stacked adjectives.

## Provenance

lidge-ai/ima2-gen skills/ima2/SKILL.md (Agent Image Prompt Protocol); lib/promptBuilder/systemPrompt.ts

## Links

- part of [ima2-gen](../repo/lidge-ai--ima2-gen.md) (`repo:lidge-ai/ima2-gen`): method:write-an-image-prompt-as-a-structured-spec-with-cutout-backgrounds provenance names 'lidge ai ima2 gen'
