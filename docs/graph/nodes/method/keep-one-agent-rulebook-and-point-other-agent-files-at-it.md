# Keep one agent rulebook and point other agent files at it

Method · `method:keep-one-agent-rulebook-and-point-other-agent-files-at-it`

Keep the rules in one root CLAUDE.md, make AGENTS.md a pointer to it, give each folder a short CLAUDE.md listed in its parent's index, and let a lint guard fail when an index misses a file or names a missing one.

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

- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`)

## Linked from

- [Record intentional odd behaviour as decision files with pinning tests](record-intentional-odd-behaviour-as-decision-files-with-pinning-tests.md) (`method:record-intentional-odd-behaviour-as-decision-files-with-pinning-tests`) alternative to this
- [Repo lint guards for agent-written text and stack rules](../verifier/repo-lint-guards-for-agent-written-text-and-stack.md) (`verifier:repo-lint-guards-for-agent-written-text-and-stack`) verifies this
