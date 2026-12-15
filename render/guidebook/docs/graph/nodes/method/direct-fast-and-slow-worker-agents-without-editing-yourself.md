# Direct fast and slow worker agents without editing yourself

Method · `method:direct-fast-and-slow-worker-agents-without-editing-yourself`

Run a director model that never edits or runs code itself and instead spawns, messages and waits on two full worker agents, a fast one for mechanical work and a slow one for hard reasoning, verifying by reading files.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/vibe-mode-active.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: director worker, vibe mode

## When to use

A task mixes mechanical edits with hard design decisions and a strong model's tokens are expensive.

## Decide

Route mechanical, well-specified work to the fast worker and ambiguous work to the slow one; the director only reads.

## Inputs

Two worker CLIs, spawn/send/wait/kill tools, read tool.

## Method

Director plans, sends each piece to the right worker, waits for turn results, reads changed files to verify, and sends corrections.

## Expected artifact

Completed work done by workers under one director's plan.

## Check

Director reads the diff of each worker turn before the next assignment.

## Failure clue

Director starts editing itself or trusts worker summaries without reading files.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/vibe-mode-active.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:direct-fast-and-slow-worker-agents-without-editing-yourself provenance names 'can1357 oh my pi'
