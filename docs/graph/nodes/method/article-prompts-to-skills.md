# Convert an article or prompt pack into focused agent skills

Method · `method:article-prompts-to-skills`

Inventory every prompt and example in a source, check for existing overlapping skills, split into one capability per skill with portable instructions, example prompts, a working demo, preview screenshot, validation and a narrow commit.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/article-prompts-to-skills/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: SKILL.md, prompts to skills, skill authoring
- 'skill authoring' also names, in rank order: `method:derive-a-personal-skill-from-the-users-own-history`, `method:write-host-neutral-agent-skills`
- 'skill md' also names, in rank order: `format:skill-md`

## When to use

Turning a tutorial, article or prompt pack into reusable skills.

## Decide

One independent capability per skill; preserve behaviour, drop the source brand and layout.

## Inputs

Source article, repository skill conventions.

## Method

Read repo instructions and full source; check git status; inventory prompts, examples, assets, acceptance criteria; search existing skills for overlap; write each SKILL.md with triggers and steps; build a demo and preview; validate; update the gallery; commit narrowly.

## Expected artifact

New skill folders with SKILL.md, demo, PROMPT.md, preview.

## Check

Each skill validates and its demo runs; no duplicate of an existing skill.

## Failure clue

One mega-skill copying the article, skills that duplicate existing ones.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/article-prompts-to-skills/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:article-prompts-to-skills summary names 'skills'
