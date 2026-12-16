# Keep one agent rulebook and point other agent files at it

Method · `method:keep-one-agent-rulebook-and-point-other-agent-files-at-it`

Keep the rules in one root CLAUDE.md, make AGENTS.md a pointer to it, give each folder a short CLAUDE.md listed in its parent's index, and let a lint guard fail when an index misses a file or names a missing one.

- Source: https://github.com/dmontgomery40/bambu-printer-mcp/blob/8d48dff8466b58dd7db7684f090d8e5e2023f3a5/AGENTS.md
- First published 2026-03-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/DMontgomery40/bambu-printer-mcp)
- Also called: agents md pointer, nested claude md index, single rulebook

## When to use

Several coding agents (Codex, Claude Code) read different instruction files in one repo.

## Decide

One copy of rules so they cannot drift; folder files hold only what someone working there needs.

## Inputs

Repo tree, rules, folder notes.

## Method

1) Root rulebook with hard rules, layout, commands, pointers. 2) AGENTS.md says read the rulebook. 3) Folder CLAUDE.md files indexed by their parent. 4) A context-index check in lint.

## Expected artifact

Tree of indexed instruction files.

## Check

Context-index check passes; no rule text duplicated in AGENTS.md.

## Failure clue

Rules added to the pointer file; folder notes nobody indexes.

## Provenance

https://github.com/New-Altitude/Oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/AGENTS.md

## Links

- part of [bambu-printer-mcp](../repo/dmontgomery40--bambu-printer-mcp.md) (`repo:dmontgomery40/bambu-printer-mcp`): graph-locators.json: definition read in dmontgomery40/bambu-printer-mcp at 8d48dff8466b58dd7db7684f090d8e5e2023f3a5, AGENTS.md
- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): method:keep-one-agent-rulebook-and-point-other-agent-files-at-it provenance names 'new altitude oddboro'

## Linked from

- [Repo lint guards for agent-written text and stack rules](../verifier/repo-lint-guards-for-agent-written-text-and-stack.md) (`verifier:repo-lint-guards-for-agent-written-text-and-stack`) verifies this
