# Build TouchDesigner networks through MCP with parameter introspection

Method · `method:build-touchdesigner-networks-through-mcp-with-parameter-introspection`

Before creating or setting any TouchDesigner operator, query its parameter info and op hints through the MCP server; prefer native create/set/wire tools over raw Python, and stop to inspect the failing node on attribute errors.

- Source: https://github.com/nousresearch/hermes-official-plugins/blob/006253fa6fd766b05461b44b28aa613111be701b/touchdesigner/skills/touchdesigner-mcp/SKILL.md
- First published 2026-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/NousResearch/hermes-official-plugins)
- Also called: real-time visuals agent, touchdesigner mcp, twozero

## When to use

An agent builds real-time or audio-reactive visuals in a running TouchDesigner instance.

## Decide

Trust live parameter introspection over remembered parameter names; use raw Python only for multi-step logic the native tools cannot express.

## Inputs

A running TouchDesigner with the MCP bridge on localhost; the visual to build.

## Method

Health-check the bridge. For each operator type, read hints and parameter info, then create operators, set parameters and wire connections with native tools. Check node errors after each step; on an attribute error, read the failing operator's info before continuing. Write script callbacks with parent-relative paths, never absolute ones.

## Expected artifact

A working operator network producing the intended output.

## Check

Error query on the network returns none; output TOP renders the expected image.

## Failure clue

Guessed parameter names from older versions silently ignored or raising attribute errors.

## Provenance

nousresearch/hermes-official-plugins touchdesigner/skills/touchdesigner-mcp/SKILL.md

## Links

- part of [Hermes official plugins](../repo/nousresearch--hermes-official-plugins.md) (`repo:nousresearch/hermes-official-plugins`): method:build-touchdesigner-networks-through-mcp-with-parameter-introspection provenance names 'nousresearch hermes official plugins'
- requires [TouchDesigner](../tool/touchdesigner.md) (`tool:touchdesigner`): method:build-touchdesigner-networks-through-mcp-with-parameter-introspection inputs names 'touchdesigner'
