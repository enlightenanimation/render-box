# Split image-to-video prompt enhancement into appearance and motion

Method · `method:split-image-to-video-prompt-enhancement-into-appearance-and-motion`

Enhance an image-to-video prompt with two separate model calls, one describing only what the first frame shows and one describing only how subjects change from it, then join them.

- Source: https://github.com/sandai-org/magi-1/blob/0fcefdef8ce2df37a3b8890979433c06eb003328/assets/prompt_enhancement_dify_dsl.yml
- First published 2025-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/SandAI-org/MAGI-1)
- Also called: first frame description, i2v prompt enhancer

## When to use

A short user prompt plus a start image for an image-to-video model.

## Decide

Keep static appearance and dynamics in separate calls so neither invents the other.

## Inputs

Start image, short user prompt.

## Method

Call one: objective appearance of subjects and setting in the image, at most about 80 words, no motion, mood or framing phrases, following example shot descriptions. Call two: treat the image as frame one and describe subject changes the prompt asks for. Concatenate appearance then motion in code.

## Expected artifact

One enhanced prompt: appearance paragraph followed by motion paragraph.

## Check

Read the appearance part for any verb of change or mood word, and the motion part for new objects absent from the image.

## Failure clue

Generated clip morphs the subject or adds objects because the description mixed imagined detail into the first frame.

## Provenance

repo:sandai-org/magi-1 assets/prompt_enhancement_dify_dsl.yml

## Links

- part of [MAGI-1](../repo/sandai-org--magi-1.md) (`repo:sandai-org/magi-1`): method:split-image-to-video-prompt-enhancement-into-appearance-and-motion provenance names 'sandai org magi 1'
