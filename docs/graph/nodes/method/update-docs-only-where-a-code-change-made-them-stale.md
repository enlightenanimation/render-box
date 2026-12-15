# Update docs only where a code change made them stale

Method · `method:update-docs-only-where-a-code-change-made-them-stale`

A docs agent runs after a commit, reads the diff and existing pages, and edits only pages that are now wrong or incomplete, preserving everything else and validating syntax.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: doc drift, docs agent

## When to use

Documentation drifts behind code in an agent-maintained repository.

## Decide

Edit existing pages only when stale, incomplete or misleading; never rewrite for style.

## Inputs

Commit diff, current docs, doc validator.

## Method

List behaviors changed by the diff; find pages that describe them; edit those passages; keep other text verbatim; run the MDX/markdown checker and repair only reported errors; for restructures, audit every source fact survives.

## Expected artifact

A small docs diff tied to the code change.

## Check

Validator passes; each edited passage maps to a changed behavior in the diff.

## Failure clue

Wholesale rewrites, invented features, dropped facts during restructuring.

## Provenance

repo:openclaw/openclaw .github/codex/prompts/docs-agent.md, docs-mdx-repair.md, .agents/skills/openclaw-refactor-docs/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:update-docs-only-where-a-code-change-made-them-stale provenance names 'openclaw openclaw'
