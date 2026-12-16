# Fix, evaluate, revise loop from a workable bug spec

Method · `method:fix-evaluate-revise-loop-from-a-workable-bug-spec`

Automate issue-to-PR with separate agents: triage skills judge issue quality, locate code and estimate effort, a spec generator writes a structured workable spec, a fixer applies it test-first, an evaluator grades the diff against the spec, and a reviser acts on the grade.

- Source: https://github.com/google-gemini/gemini-cli/blob/47337ee168e88a99efc7a3f88fefcb539156d9e6/tools/caretaker-agent/cloudrun/pr-generator/workflow/orchestrator.py
- First published 2025-04-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-gemini/gemini-cli)
- Also called: bug fixer agent, caretaker agent, code evaluator prompt, issue triage agent, workable spec

## When to use

A repository wants unattended agents to turn incoming bug reports into reviewed fixes.

## Decide

Stop early on spam or missing information; only issues with a generated spec reach the fixer; the evaluator, not the fixer, decides whether the diff ships.

## Inputs

GitHub issue, repository checkout, the JSON workable spec (problem, root cause, files to modify, testing strategy).

## Method

1) Quality skill: spam, empty, needs info, or OK. 2) Code explorer finds source, coupled UI and test files. 3) Effort skill estimates size. 4) Spec generator writes the workable spec JSON. 5) Fixer reproduces with a failing test, applies the plan, runs tests. 6) Evaluator reads spec plus diff and grades correctness, security, readability, tests. 7) Reviser addresses the evaluator's points; repeat 6-7. 8) Triage quality is itself scored against golden specs.

## Expected artifact

A diff with a passing regression test and an evaluator verdict, plus triage labels.

## Check

Evaluator verdict pass; triage eval set agreement with golden specs.

## Failure clue

Fixer edits files outside the spec's list; evaluator approves without running tests; specs generated for issues that needed more information.

## Provenance

https://github.com/google-gemini/gemini-cli/tree/47337ee168e88a99efc7a3f88fefcb539156d9e6/tools/caretaker-agent/

## Links

- part of [gemini-cli](../repo/google-gemini--gemini-cli.md) (`repo:google-gemini/gemini-cli`): method:fix-evaluate-revise-loop-from-a-workable-bug-spec provenance names 'google gemini gemini cli'
