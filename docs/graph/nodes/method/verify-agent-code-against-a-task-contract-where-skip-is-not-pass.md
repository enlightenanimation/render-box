# Verify agent code against a task contract where skip is not pass

Method · `method:verify-agent-code-against-a-task-contract-where-skip-is-not-pass`

Write each task as a contract (intent, decisions, boundaries, BDD scenarios bound to test selectors); the agent implements, a deterministic CLI lints and verifies scenario by scenario, and skipped or uncertain verdicts block like failures.

- Source: https://github.com/zhanghandong/agent-spec/blob/2483398da89bd392186849bb865aae969667ac0a/skills/agent-spec-tool-first/SKILL.md
- First published 2026-03-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/ZhangHanDong/agent-spec)
- Also called: BDD contract, agent-spec, spec driven agent, task contract
- 'agent spec' also names, in rank order: `repo:zhanghandong/agent-spec`

## When to use

Delegating a coding task to an agent where a person should review the contract, not every diff.

## Decide

Fix code from evidence, never edit the spec to pass; escalate after three failures on one scenario.

## Inputs

Task spec file, codebase, test suite.

## Method

Write or render the contract. Implement against intent, decisions and boundaries. Run lifecycle (lint, verify, report) as JSON. For each failing scenario read the evidence and fix code; for a skip, check the test selector names a real test. Rerun. Run the guard on the change scope before commit; stamp results into commit trailers.

## Expected artifact

Code plus a lifecycle report where every scenario passes.

## Check

All scenarios pass with evidence; no skip; guard clean on changed files.

## Failure clue

Green run with skipped scenarios, or a spec edited to match the code.

## Provenance

zhanghandong/agent-spec skills/agent-spec-tool-first, skills/agent-spec-authoring, .cursorrules

## Links

- part of [agent-spec](../repo/zhanghandong--agent-spec.md) (`repo:zhanghandong/agent-spec`): method:verify-agent-code-against-a-task-contract-where-skip-is-not-pass provenance names 'zhanghandong agent spec'
