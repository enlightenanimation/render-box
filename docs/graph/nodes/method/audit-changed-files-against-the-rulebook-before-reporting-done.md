# Audit changed files against the rulebook before reporting done

Method · `method:audit-changed-files-against-the-rulebook-before-reporting-done`

Run a read-only audit subagent over the changed files at the end of each task to check them against the repository rulebook before the task is reported complete.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/.claude/agents/completionist.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: completion audit, final gate subagent

## When to use

An agent finishes a feature in a repo with written operating rules.

## Decide

Audit is a separate pass with its own context, not the implementing agent self-grading.

## Inputs

List of changed files or git diff, rulebook.

## Method

Derive the changed set; check each against rules (no stubs or mocks, docs and tests updated, banned characters, explicit staging); report violations with file and line; fix before claiming done.

## Expected artifact

Audit report listing pass or each violation.

## Check

Introduce a known violation and confirm the audit flags it.

## Failure clue

Tasks reported done with TODOs, missing docs or rule breaks.

## Provenance

repo:nirholas/three.ws .claude/agents/completionist.md; CLAUDE.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:audit-changed-files-against-the-rulebook-before-reporting-done provenance names 'nirholas three ws'
