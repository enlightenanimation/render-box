# Compile text to a rig-independent clip through a schema-bound motion score

Method · `method:compile-text-to-motion-through-a-schema-bound-motion-score`

Compile a prompt into a humanoid clip deterministically: known actions compile directly; others become a motion score validated against a schema whose enums come from the live vocabulary.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/motion/plugins/motion-clip-compiler/skills/motion-clip-cli/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: motion score, procedural animation, text to motion
- 'motion score' also names, in rank order: `method:condition-anime-i2v-prompts-with-appended-aesthetic-and-motion-scores`

## When to use

An avatar needs a new procedural gesture or action and no mocap clip exists.

## Decide

Prompt lane for listed actions; hand-written score for the rest; drop root translation for in-place clips.

## Inputs

Prompt or score; target rig.

## Method

List the vocabulary; try the prompt; on unrecognised motion read the schema and write a score; compile; read warnings; keep the score for edits.

## Expected artifact

A three.js AnimationClip JSON plus the score that produced it.

## Check

Same input yields the same clip; schema validation passes.

## Failure clue

An unrecognised-motion exit means the prompt is outside the vocabulary; invented enum words are rejected.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/motion/plugins/motion-clip-compiler/skills/motion-clip-cli/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:compile-text-to-motion-through-a-schema-bound-motion-score provenance names 'nirholas three ws'
