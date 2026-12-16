# Write a self-contained agent work order that re-measures first

Method · `method:self-contained-agent-work-order-with-step-zero-remeasure`

A paste-and-run order for an unattended coding agent: dated status line, binding operating clause, Step 0 re-derivation of state, scoped files, tasks, checkable definition of done, and a never-blocked table.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent prompt file, definition of done, never blocked table, step 0, work order
- 'definition of done' also names, in rank order: `method:audit-deliverables-against-evidence-before-declaring-a-goal-done`, `method:carry-a-requirement-from-verifiable-expected-effect-to-evidenced-outcome`

## When to use

Handing a scoped job to an agent session that will run without anyone to answer questions, possibly alongside many others.

## Decide

Put every fact and rule in the file; make status claims dated and re-verified, never trusted; list allowed stops explicitly.

## Inputs

The goal stated as an outcome, last measured facts, files in scope, owner-only gates, test commands.

## Method

Title as the user-visible outcome; dated Status line; operating clause (finish in-session, named stop gates); Step 0 re-measures live state; tasks; definition of done where every line is checkable; table mapping each likely blocker to a route-around; fixed report format; archive the file when done or append what remains and who owns it.

## Expected artifact

A markdown order file plus, at the end, a report with measured outputs and a status line or an archived file.

## Check

Every definition-of-done line is verified with command output; unverifiable lines are named, not claimed.

## Failure clue

Agent ends with a question or a plan; stale status copied forward without Step 0; done claimed on lines that were never run.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/*.md, prompts/finish/_context/quality-bar-_shared.md, .claude/skills/self-unblock-playbook/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:self-contained-agent-work-order-with-step-zero-remeasure provenance names 'nirholas three ws'

## Linked from

- [Write a sandboxed work order for a local coding model](write-a-sandboxed-work-order-for-a-local-coding-model.md) (`method:write-a-sandboxed-work-order-for-a-local-coding-model`) alternative to this
