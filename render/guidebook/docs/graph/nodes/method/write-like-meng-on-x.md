# Write in one person's voice from a deduplicated post corpus

Method · `method:write-like-meng-on-x`

Draft or refine social posts in a specific author's voice from a voice profile, a deduplicated corpus of their posts and a source map of facts, checking new drafts for repeated angles and refreshing the corpus by script.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/write-like-meng-on-x/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: corpus-conditioned writing, tweet voice, voice cloning text

## When to use

Posts must sound like a specific author and avoid repeating earlier angles.

## Decide

Condition on the author's real posts and facts; never invent personal details.

## Inputs

Voice profile, authored-post corpus, content source map.

## Method

Read the profile; read only relevant fact rows; search the corpus for similar angles; draft; check wording and angle duplication; update the corpus with a script check.

## Expected artifact

Post drafts and an updated corpus.

## Check

Duplication checks pass; corpus script check passes.

## Failure clue

Generic AI tone, repeated angles, made-up facts.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/write-like-meng-on-x/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:write-like-meng-on-x provenance names 'mengto skills'
