# Run the proving command before claiming done

Method · `method:run-the-proving-command-before-claiming-done`

Before an agent says tests pass, a build works or a bug is fixed, it names the command that proves the claim, runs it fresh and in full, reads the exit code and failures, and states the actual status with that evidence.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/verification-before-completion/SKILL.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: evidence before claims, no completion claim without verification, verification before completion

## When to use

An agent is about to report success, commit, or open a PR.

## Decide

The claim decides the command: tests -> test run with 0 failures; bug fixed -> the original symptom re-run; agent finished -> the diff, not its report.

## Inputs

The claim, the repository commands.

## Method

1) Identify the command that proves the claim. 2) Run it completely now, not a previous run. 3) Read the whole output and exit code; count failures. 4) If it disagrees, report the real state with the output. 5) Only if it agrees, state the claim and cite the evidence. Words like should or probably mean step 2 was skipped.

## Expected artifact

A status message that quotes fresh command evidence.

## Check

The cited output was produced in the same turn and matches the claim.

## Failure clue

Claims based on a linter for a build, on a subagent's self-report, or on a run from before the last edit.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/verification-before-completion/SKILL.md

## Links

- part of [superpowers (obra)](../repo/obra--superpowers.md) (`repo:obra/superpowers`): method:run-the-proving-command-before-claiming-done provenance names 'superpowers'
- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:run-the-proving-command-before-claiming-done provenance names 'zai org zcode'
