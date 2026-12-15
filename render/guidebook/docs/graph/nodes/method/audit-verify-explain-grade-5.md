# Audit, verify with evidence, explain simply

Method · `method:audit-verify-explain-grade-5`

Treat every answer as audit what changed, verify with direct evidence in a strict preference order (tests, running it, artifacts, static reading, labelled inference) and explain plainly without hiding risks.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/audit-verify-explain-grade-5/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: evidence ladder, plain explanation, verify claims

## When to use

Reviewing a change, validating a fix or summarising results for non-technical readers.

## Decide

Use the highest available evidence rung; never call inference verified.

## Inputs

Diff, tests, running app, logs, artifacts.

## Method

Find the source of truth; audit for bugs, edge cases, stale assumptions; verify with tests or running the artifact first; label what is inferred; explain in simple language with risks kept visible.

## Expected artifact

A short report separating verified, inferred and unknown.

## Check

Each claim cites its evidence rung.

## Failure clue

Calling something verified that was only read, explanations that hide risk.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/audit-verify-explain-grade-5/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:audit-verify-explain-grade-5 provenance names 'mengto skills'
