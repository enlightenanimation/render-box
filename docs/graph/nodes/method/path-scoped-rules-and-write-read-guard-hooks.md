# Enforce code rules with path-scoped rule files and tool hooks

Method · `method:path-scoped-rules-and-write-read-guard-hooks`

Attach rule files to path globs so they load when an agent reads matching files, and run PreToolUse hooks that refuse whole-file reads of large docs, unsafe writes and bad commits before the tool runs.

- Also called: PreToolUse hook, path scoped rules, read guard, write guard

## When to use

Agents edit many file kinds (shaders, scenes, data, UI) with different standards.

## Decide

Prefer hooks that observe and refuse with a reason over prose reminders; scope rules by path, not globally.

## Inputs

Rule files with paths frontmatter, hook scripts, settings.json wiring.

## Method

1. Write one rules file per file family with paths globs. 2. Wire PreToolUse hooks for Read, Write, Edit and Bash commit/push. 3. Make each hook print a clear refusal and the fix. 4. Log agent spawns and stops for audit.

## Expected artifact

Hooks that block a bad action with a message the agent can act on.

## Check

Attempt a whole-file read of a large design doc: the hook refuses and lists headings to read by section.

## Failure clue

Hooks write into the wrong tree: the hook did not resolve the project root first.

## Provenance

donchitos/claude-code-game-studios .claude/rules/, .claude/hooks/, .claude/docs/hooks-reference.md

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`)
