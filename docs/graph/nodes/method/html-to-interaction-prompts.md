# Turn an HTML reference into a screenshot-backed interaction prompt pack

Method · `method:html-to-interaction-prompts`

Identify the important interactions in a page, capture visual evidence for each, write flexible reusable prompts with screenshots under each title, verify the article renders and commit only intended files.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/html-to-interaction-prompts/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: html to prompts, interaction prompts, prompt pack
- 'prompt pack' also names, in rank order: `method:generate-spoken-dialogue-data-with-scenario-prompt-packs`

## When to use

An HTML page from which reusable animation and interaction prompts should be extracted.

## Decide

Few deep inspirations (e.g. five), not many shallow ones.

## Inputs

HTML file or live page.

## Method

Run the page; list distinctive interactions; capture states per interaction; write a prompt per interaction generalised away from the brand; insert screenshots; render and check the article; stage narrowly.

## Expected artifact

An article with prompts and screenshots.

## Check

Article renders; each prompt has its screenshot; git diff check clean.

## Failure clue

Screenshot galleries with shallow prompts, brand details left in prompts.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/html-to-interaction-prompts/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:html-to-interaction-prompts provenance names 'mengto skills'
