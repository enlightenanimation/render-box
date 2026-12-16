# Compile sprite animation prompts and QA from one versioned motion recipe

Method · `method:compile-sprite-animation-prompts-and-qa-from-one-versioned-motion-recipe`

One versioned recipe per motion (idle, walk, attack, downed) compiles both the prompt, in fixed clause order, and its QA contract: frame phases, loop seam, grounding, motion range, foot-line tolerance, required props, allowed VFX.

- Source: https://github.com/dreiachse-cyber/image-cockpit-for-codex-workflows/blob/d837e0d8a4a69ed372256b2a2065594312c9cf1e/docs/qa/motion-recipe-prompt-compiler.md
- First published 2026-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/dreiachse-cyber/image-cockpit-for-codex-workflows)
- Also called: motion recipe, prompt compiler, sprite animation qa
- 'motion recipe' also names, in rank order: `method:author-a-motion-style-recipe-card`

## When to use

A sprite tool offers several animation presets whose prompts and checks drift apart.

## Decide

One recipe registry is the only source for prompt, negative prompt, QA profile, FPS and export defaults.

## Inputs

Recipe registry; source character image; directions.

## Method

1) Define each motion as a recipe with id and version. 2) Compile clauses in order: hard constraints, motion, phases, identity, direction, background, negative; dedupe. 3) Compile the QA contract from the same recipe. 4) Store recipe id, version and compiler version in every job manifest. 5) Resolve legacy presets to versions with a warning.

## Expected artifact

Generated direction sheets plus a manifest naming recipe and QA profile.

## Check

QA measures margins, foot line and frame-to-frame difference per the recipe before publishing frames.

## Failure clue

Unknown recipe versions silently interpreted, or QA guessing from the action name.

## Provenance

https://github.com/dreiachse-cyber/image-cockpit-for-codex-workflows/blob/d837e0d8a4a69ed372256b2a2065594312c9cf1e/docs/qa/motion-recipe-prompt-compiler.md

## Links

- part of [Image Cockpit](../repo/dreiachse-cyber--image-cockpit-for-codex-workflows.md) (`repo:dreiachse-cyber/image-cockpit-for-codex-workflows`): method:compile-sprite-animation-prompts-and-qa-from-one-versioned-motion-recipe provenance names 'dreiachse cyber image cockpit for codex workflows'
