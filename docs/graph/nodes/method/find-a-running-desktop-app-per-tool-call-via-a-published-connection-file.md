# Find a running desktop app per tool call via a published connection file

Method · `method:find-a-running-desktop-app-per-tool-call-via-a-published-connection-file`

An MCP server for a desktop editor rereads a connection file (port, pid, token path) on every tool call, so the app can start, quit or move ports while the client stays connected; headless mode runs the engine in-process.

- Source: https://github.com/storytold/filmcraft/blob/1ccb462c1277cb9cfbdc9bdfbdcc0df322258dcb/docs/agents.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/storytold/filmcraft)
- Also called: MCP to desktop app, agent link, headless engine session

## When to use

Agents must drive a desktop creative app that the user also opens and closes.

## Decide

Publish connection details from the app; never put ports or tokens in client config.

## Inputs

App with local control channel, owner-only token file, MCP server command.

## Method

App writes connection file when agents are enabled and deletes it when disabled; MCP server reads it per call; when absent, answer an error, open the app, or fall back to an in-process headless session as configured.

## Expected artifact

Agent tool calls that reach the current app instance or a headless engine.

## Check

Restart the app on a new port mid-session; next tool call still succeeds.

## Failure clue

Stale port in client config; token readable by other users; headless session not confined to folders.

## Provenance

storytold/filmcraft @1ccb462c docs/agents.md

## Links

- part of [FilmCraft](../repo/storytold--filmcraft.md) (`repo:storytold/filmcraft`): method:find-a-running-desktop-app-per-tool-call-via-a-published-connection-file provenance names 'storytold filmcraft'
