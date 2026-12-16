# Infer grounded sound sources from an image as loudness-ordered JSON

Method · `method:infer-grounded-sound-sources-from-an-image-as-loudness-ordered-json`

Ask a vision model for two to eight plausible sounds from visible objects, each with a short diffusion prompt, a visible grounding label and a peak level, ordered loudest first, as strict JSON for a sound generator and spatialiser.

- Source: https://github.com/humathe/sonoworld/blob/83e8ae8b738fb0a2d56d8cf15fe814c632adedcf/configs/prompts/default_uncond.txt
- First published 2026-03-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/HuMathe/sonoworld)
- Also called: foley prompt, image to sound, soundscape from picture

## When to use

A still or a 3D scene view needs an ambient soundscape tied to what is visible.

## Decide

Only sounds of visible things; few simple words per prompt; levels relative to the loudest.

## Inputs

One image, a vision model, a text-to-audio model.

## Method

Prompt for a JSON array with diffusion prompt (at most ten common words), grounding label (one or two words naming a visible object) and peak dB, loudest to softest; ground each label in the image to place the source; generate each sound; mix at the given levels.

## Expected artifact

A JSON sound list and a mixed soundscape.

## Check

Each label found in the image; JSON parses; loudness order kept in the mix.

## Failure clue

Sounds for things not in frame; long prompts that the audio model ignores.

## Provenance

humathe/sonoworld configs/prompts/default_uncond.txt

## Links

- part of [sonoworld](../repo/humathe--sonoworld.md) (`repo:humathe/sonoworld`): method:infer-grounded-sound-sources-from-an-image-as-loudness-ordered-json provenance names 'humathe sonoworld'
- uses [JSON](../format/json.md) (`format:json`): method:infer-grounded-sound-sources-from-an-image-as-loudness-ordered-json summary names 'json'
