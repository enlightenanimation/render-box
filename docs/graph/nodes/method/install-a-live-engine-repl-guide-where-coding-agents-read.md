# Install a live-engine REPL guide where coding agents read

Method · `method:install-a-live-engine-repl-guide-where-coding-agents-read`

Ship a command that writes the guide for working inside a running game (globals, node paths, engine-thread timing, per-frame handlers, sharing one game among agents) as a Claude skill or a marked AGENTS.md section that later runs replace.

- Also called: 2dog skill, agent guide generator, live game REPL

## When to use

A tool exposes a live runtime that coding agents should drive.

## Decide

Generate the guide from the tool so it stays current; replace only its own marked section; skip writing unchanged files.

## Inputs

Project path, target agents (Claude, Codex).

## Method

Render the guide text; write .claude/skills/<name>/SKILL.md and/or the marked block in AGENTS.md; support dry run; print the same text from the REPL help.

## Expected artifact

An up-to-date agent guide in the place each agent loads.

## Check

Run twice: second run writes nothing; marked section replaced, rest of AGENTS.md untouched.

## Failure clue

Stale guide after a tool update; duplicated sections.

## Provenance

2dog docs/content/cli/skill.md

## Links

- part of [2dog](../repo/outfox--2dog.md) (`repo:outfox/2dog`)
- uses [godot](../tool/godot.md) (`tool:godot`)
