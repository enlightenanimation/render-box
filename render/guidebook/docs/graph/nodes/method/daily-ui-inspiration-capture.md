# Recurring dated UI inspiration capture bundle

Method · `method:daily-ui-inspiration-capture`

Run a project runbook to produce a dated article-ready bundle of UI inspirations (screenshots, motion clips, builder prompts) with a manifest and a duplicate check against earlier days.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/daily-ui-inspiration-capture/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: daily bundle, duplicate check, inspiration capture

## When to use

A recurring inspiration-gathering workflow needs a repeatable, validated output.

## Decide

Treat the project runbook as source of truth; output a bundle, not a screenshot dump.

## Inputs

Project runbook, sources, previous manifests.

## Method

Read local instructions and runbook; check git status; collect items; capture screenshots and videos; write prompts; write manifest; run the duplicate checker; verify the article renders.

## Expected artifact

A dated folder with manifest, media and article.

## Check

Duplicate script passes against previous bundles; manifest fields complete.

## Failure clue

Repeated items across days, bundle missing required media.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/daily-ui-inspiration-capture/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:daily-ui-inspiration-capture provenance names 'mengto skills'
