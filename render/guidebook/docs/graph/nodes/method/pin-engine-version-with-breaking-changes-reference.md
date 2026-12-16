# Pin the engine version and give agents a breaking-changes reference

Method · `method:pin-engine-version-with-breaking-changes-reference`

Record the exact engine version, and keep a per-engine reference of breaking changes, deprecated APIs and current practice for versions newer than the model’s training, which agents read before writing engine code.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/setup-engine/references/11-upgrade.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: deprecated api list, engine reference, knowledge gap

## When to use

An agent writes code for an engine release newer than its training data.

## Decide

Treat post-cutoff engine versions as a known knowledge gap and load the reference per module.

## Inputs

Engine and version, release notes.

## Method

1. Pin the version in project config. 2. Determine the gap between training cutoff and version. 3. Fill reference docs: version, breaking changes, deprecated APIs, best practices, per-module notes. 4. Have a technical-director gate review engine-version risk.

## Expected artifact

docs/engine-reference/<engine>/ files.

## Check

Generated code uses no API listed as removed for the pinned version.

## Failure clue

Code compiles for an older engine only: the reference was not loaded for that module.

## Provenance

donchitos/claude-code-game-studios docs/engine-reference/, .claude/skills/setup-engine/

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:pin-engine-version-with-breaking-changes-reference provenance names 'donchitos claude code game studios'
