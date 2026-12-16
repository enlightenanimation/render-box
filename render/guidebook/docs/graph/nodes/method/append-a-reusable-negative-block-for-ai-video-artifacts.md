# Append a reusable negative block for AI video artifacts

Method · `method:append-a-reusable-negative-block-for-ai-video-artifacts`

Keep a curated list of exclusions for recurring AI-video failures (melting hands, plastic skin, flicker, game-CG look) and append the relevant part per model.

- Source: https://github.com/jnmetacode/ai-shortfilm-prompts/blob/7faf58c7e0bc05887e7db4cf6b24794d7957f13b/templates/negative-prompts.md
- First published 2026-05-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/jnMetaCode/ai-shortfilm-prompts)
- Also called: anti-artifact, negative prompt, video prompt

## When to use

Generated clips show the usual artifacts.

## Decide

Include only blocks relevant to the shot; respect models that ignore negatives.

## Inputs

Shot type, target model.

## Method

Pick the anatomy, skin, temporal and style blocks that apply; append to the positive prompt or negative field.

## Expected artifact

Prompt with a negative block.

## Check

Fewer artifacts across rerolls.

## Failure clue

Over-long negatives diluting the positive prompt.

## Provenance

github.com/jnmetacode/ai-shortfilm-prompts templates/negative-prompts.md

## Links

- part of [ai-shortfilm-prompts](../repo/jnmetacode--ai-shortfilm-prompts.md) (`repo:jnmetacode/ai-shortfilm-prompts`): method:append-a-reusable-negative-block-for-ai-video-artifacts provenance names 'jnmetacode ai shortfilm prompts'
