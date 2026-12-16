# Verify a PR in a sandbox and publish the evidence

Method · `method:verify-a-pr-in-a-sandbox-and-publish-the-evidence`

Check out a pull request in an isolated sandbox, build it, exercise the changed behaviour end to end with real runs, and write a report of what was run and observed, optionally posted to the PR.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/verify-pr/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: deep pr verification, sandboxed review, verify pr

## When to use

A PR needs evidence beyond CI before merge.

## Decide

Run the changed behaviour for real; report observations, not opinions; mark anything not exercised as unverified.

## Inputs

PR number, sandbox, build commands.

## Method

Fetch the PR into a sandbox; build; derive scenarios from the diff and linked issue; run each and capture output; compare with the claimed behaviour; write a report with commands, results and gaps; publish only when asked.

## Expected artifact

A verification report tied to the PR head.

## Check

Each claim in the PR has a run that shows it, or is listed as unverified.

## Failure clue

Report repeats the PR description without runs.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/verify-pr/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:verify-a-pr-in-a-sandbox-and-publish-the-evidence provenance names 'qwenlm qwen code'
