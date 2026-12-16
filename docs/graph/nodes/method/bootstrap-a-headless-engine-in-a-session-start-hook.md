# Bootstrap a headless engine in a session-start hook

Method · `method:bootstrap-a-headless-engine-in-a-session-start-hook`

In a cloud agent session, an async session-start hook installs dependencies and a pinned headless Godot, launches the editor and MCP server, and documents quick readiness probes so tools work without blocking session start.

- Source: https://github.com/hi-godot/godot-ai/blob/24e776c39681bd0643a8182e8281b8b1bbd0abd1/CHANGELOG.md
- First published 2026-04-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/hi-godot/godot-ai)
- Also called: headless godot, session start hook

## When to use

Agents in fresh cloud containers need a running engine editor for MCP tools and tests.

## Decide

Async idempotent hook with cached downloads; engine version pinned to CI; telemetry off.

## Inputs

Pinned engine version, project path, MCP endpoint.

## Method

Hook returns async immediately, installs a venv and the engine if missing, starts the editor headless, starts the server; agents check venv, binary, editor process and an MCP initialize call before dependent commands.

## Expected artifact

A ready headless editor and MCP server within about 15-60 s.

## Check

The MCP initialize probe returns success.

## Failure clue

Version drift between hook and CI; dependent commands fired before readiness.

## Provenance

https://github.com/hi-godot/godot-ai .claude/hooks/session-start.sh

## Links

- part of [godot-ai](../repo/hi-godot--godot-ai.md) (`repo:hi-godot/godot-ai`): method:bootstrap-a-headless-engine-in-a-session-start-hook provenance names 'hi godot godot ai'
- uses [godot](../tool/godot.md) (`tool:godot`): method:bootstrap-a-headless-engine-in-a-session-start-hook summary names 'godot'
