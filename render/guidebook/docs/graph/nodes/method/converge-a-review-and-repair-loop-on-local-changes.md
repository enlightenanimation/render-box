# Converge a review-and-repair loop on local changes

Method · `method:converge-a-review-and-repair-loop-on-local-changes`

Repeatedly review the working tree or a PR, fix the findings that are real, re-run checks and stop when a round finds nothing new; the same loop answers CI failures and trusted review threads on a PR.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/autofix/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: autofix, fix ci and review comments, review until clean, simplify pass

## When to use

A change is ready for review, or a PR has red CI, conflicts or open review threads.

## Decide

Fix only findings that survive verification; stop when a full round adds nothing; never weaken checks to go green.

## Inputs

Diff or PR number, repo checks, review threads.

## Method

Review the diff for bugs and cleanups; verify each finding; apply the fixes; run the focused checks; repeat until convergence; for a PR, work in its own worktree, push, reply to and resolve the threads it fixed.

## Expected artifact

A clean diff or PR plus a record of each round's findings and fixes.

## Check

Final round reports no new findings and all checks pass.

## Failure clue

The loop oscillates between two edits, or fixes are made to unverified findings.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/autofix/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/autofix-pr/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/simplify/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:converge-a-review-and-repair-loop-on-local-changes provenance names 'qwenlm qwen code'
