# Make a CLI safe for unattended agent runs

Method · `method:make-a-cli-safe-for-unattended-agent-runs`

Agent-mode rules for a command-line tool: results on stdout, messages on stderr, never prompt without a person, confirmation by flag, and a test that runs every command the way an agent does.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/packages/cli/AGENTS.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: agent mode CLI, no prompts in CI, stdout is data, unattended

## When to use

Building or changing a CLI that coding agents and CI call without a terminal.

## Decide

Detect unattended runs (no TTY, CI, inside an agent, or an env flag) and refuse to prompt; destructive steps require an explicit yes flag.

## Inputs

The command set and its prompt and spinner helpers.

## Method

Route all prompts and spinners through one wrapper that checks the unattended state; print machine-readable results only on stdout; send progress, warnings and errors to stderr; fail with a clear confirmation-required error instead of waiting; add a test that runs every registered command non-interactively.

## Expected artifact

CLI whose commands never block on input when unattended.

## Check

The agent-mode test runs all commands without hanging; stdout parses as data.

## Failure clue

A command that hangs waiting for input in CI; progress text mixed into JSON output.

## Provenance

heygen-com/hyperframes packages/cli/AGENTS.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:make-a-cli-safe-for-unattended-agent-runs provenance names 'heygen com hyperframes'
