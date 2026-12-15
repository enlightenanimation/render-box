# Gate agent commits with blocking pre-tool hooks

Method · `method:gate-agent-commits-with-blocking-pre-tool-hooks`

Shell hooks read the agent's tool call JSON; on a git commit or PR command they scan staged changes for project-specific defects (unchecked results, non-exhaustive unions, unjustified suppressions, unsafe patterns, a11y) and exit 2 to block, while post-edit hooks only inform.

- Source: https://github.com/andymai/gridfinity-layout-tool/blob/804cda0c5e6a218125f66e640fa76365502598d6/.claude/skills/quality-gates/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/andymai/gridfinity-layout-tool)
- Also called: claude hooks, commit gate, post edit test, pretooluse exit 2

## When to use

Agents commit code with recurring defect classes that review keeps catching.

## Decide

Block only on precise, cheap checks with a documented legitimate unblock; warn for heuristics (coverage, effect cleanup).

## Inputs

Hook config, the defect classes found in git history.

## Method

1) Register PreToolUse hooks on Bash matching git commit / gh pr create. 2) Parse the command from stdin JSON with jq. 3) Scan staged files for each defect class. 4) Exit 2 with the reason to block, 0 to allow. 5) PostToolUse hooks on Edit/Write run related tests or format and print failures only.

## Expected artifact

Hook scripts plus settings.json wiring.

## Check

A seeded defect is blocked; clean commits pass in seconds.

## Failure clue

Noisy blockers that agents learn to bypass; hooks that silently pass when jq is missing.

## Provenance

andymai/gridfinity-layout-tool .claude/hooks/; .claude/settings.json

## Links

- part of [gridfinity-layout-tool](../repo/andymai--gridfinity-layout-tool.md) (`repo:andymai/gridfinity-layout-tool`): method:gate-agent-commits-with-blocking-pre-tool-hooks provenance names 'andymai gridfinity layout tool'
