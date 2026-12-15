# Discover a checker command, then dispatch repair agents

Method · `method:discover-a-checker-command-then-dispatch-repair-agents`

For 'fix all lint/type errors' jobs, first find and run once the exact project command that surfaces those diagnostics in a parseable form, then parse its output and assign files to repair agents.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/cleanse/prompts/discovery.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: cleanse, lint fixer

## When to use

A request to clear one class of diagnostics across a repository.

## Decide

Discovery is read-only and must prove the command runs and parses; repair is separate.

## Inputs

The request, project manifests and scripts.

## Method

Inspect manifests for the tool; prefer project-local binaries; pick machine-readable output or gcc-style lines; run once to verify; return one JSON spec; the orchestrator runs it, groups diagnostics by file and dispatches repair agents, then re-runs to confirm.

## Expected artifact

Zero diagnostics from the discovered command.

## Check

Re-run the checker after repair and compare counts.

## Failure clue

Global tool versions differ from the project's, so counts disagree.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/cleanse/prompts/discovery.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:discover-a-checker-command-then-dispatch-repair-agents provenance names 'can1357 oh my pi'
