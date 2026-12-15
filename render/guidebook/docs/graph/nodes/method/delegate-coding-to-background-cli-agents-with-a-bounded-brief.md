# Delegate coding to background CLI agents with a bounded brief

Method · `method:delegate-coding-to-background-cli-agents-with-a-bounded-brief`

A host agent routes coding work to Codex, Claude Code or OpenCode sessions running in the background, each with a scoped task, workspace and stop condition, and reads results back.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: ACP, agent router, background coding agent

## When to use

A request needs real code changes that would block the main conversation, or several independent fixes.

## Decide

Delegate multi-file or long work; keep quick edits and read-only lookups in the host.

## Inputs

Task brief, target repository or worktree, chosen CLI harness, permissions.

## Method

Pick the harness by availability; start a session per task with objective, files, checks and stop condition; isolate each in its own worktree; monitor progress; collect diff, check output and summary; verify before merging.

## Expected artifact

One verified diff per task with the checks the worker ran.

## Check

Run the stated checks on the returned diff yourself before reporting success.

## Failure clue

Workers sharing one checkout; vague briefs that make the worker ask questions; accepting a worker's claim without running checks.

## Provenance

repo:openclaw/openclaw skills/coding-agent/SKILL.md, extensions/acpx/skills/acp-router/SKILL.md, skills/gh-issues/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:delegate-coding-to-background-cli-agents-with-a-bounded-brief provenance names 'openclaw openclaw'
