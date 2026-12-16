# Augment a fixed-camera video by tagging and swapping condition phrases in its caption

Method · `method:augment-a-fixed-camera-video-by-tagging-swappable-caption-phrases`

Caption the source clip, have an LLM tag only literally written weather, time-of-day or lighting phrases, swap them for target values, then polish the prompt for a video-to-video transfer model so the scene layout stays fixed.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/skills/physical-ai-video-data-augmentation/assets/cookbooks/city_traffic/augmentation/prompts/template_generation_system_prompt.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: Cosmos Transfer augmentation, prompt polishing, time of day swap, video data augmentation, weather swap

## When to use

You need many condition variants (weather, time of day, lighting, floor state) of the same real clip for training or review.

## Decide

Declare per scene which variables may change; tag only phrases written in the caption; never touch objects, signage or vehicle lamps.

## Inputs

Source video, its caption, the scene's allowed variables and values, a transfer model endpoint.

## Method

Write one tagging system prompt per scene: the camera note, the allowed variables with value lists, hard exclusions (vehicles, road graphics, lamps), a disambiguation rule and worked examples; output a bare JSON array of {category, exact words}. Replace tagged phrases with the target value. Run a second polishing prompt that rewrites the edited caption for the transfer model while keeping the fixed camera and layout. Generate, then score with the pipeline's evaluators.

## Expected artifact

Augmented clips whose captions differ from the source only in the declared condition phrases.

## Check

Tagger output parses as a bare JSON array of exact caption substrings; generated clip keeps the source layout and shows the target condition.

## Failure clue

Tagged words not present verbatim in the caption; headlights tagged as time of day; layout drifts after polishing.

## Provenance

NVIDIA/skills skills/physical-ai-video-data-augmentation/assets/cookbooks/*/augmentation/prompts @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:augment-a-fixed-camera-video-by-tagging-swappable-caption-phrases provenance names 'nvidia skills'
