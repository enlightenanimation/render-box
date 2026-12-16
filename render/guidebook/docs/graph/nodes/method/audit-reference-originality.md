# Audit a site against its references for originality risk

Method · `method:audit-reference-originality`

Build a registry of every reference and the shipped site, compare by category (copy, brands, numbers, images, layout, motion, code), pair each red flag with exact evidence on both sides, and never turn unchecked categories into passes.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/audit-reference-originality/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: originality check, plagiarism audit, reference overlap

## When to use

Checking a generated or designed site against its supplied references.

## Decide

Distinguish common visual grammar from distinctive copying; call findings risks, not legal plagiarism.

## Inputs

Reference corpus (pages, captures, copy, assets), current and historical site output.

## Method

Register sources; capture the full shipped site; run a category pass list; record evidence pairs; separate fact, inference and unknown; propose concrete fixes only if asked.

## Expected artifact

An originality audit table with evidence and fixes.

## Check

Every flag has both evidences; every category has a row even if unchecked.

## Failure clue

Clearing a site from a homepage screenshot only, unsupported legal claims.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/audit-reference-originality/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:audit-reference-originality provenance names 'mengto skills'

## Linked from

- [Reference originality audit](../verifier/reference-originality-audit.md) (`verifier:reference-originality-audit`) verifies this
