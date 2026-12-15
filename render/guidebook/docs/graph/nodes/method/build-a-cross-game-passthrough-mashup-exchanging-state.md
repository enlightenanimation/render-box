# Build a cross-game passthrough mashup exchanging state

Method · `method:build-a-cross-game-passthrough-mashup-exchanging-state`

Run two games at once and exchange state, rendering and collision through a local bridge, or port one game's content into another, choosing the route from a table of prior mashup projects.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.claude/skills/mashup-mods/references/mashup-cases.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: cross-game mod, game mashup, passthrough mod, total conversion

## When to use

A request asks for one game's world or mechanic inside another.

## Decide

Prefer passthrough over porting when both games run locally; check ownership and versions first.

## Inputs

Two installed games, modding routes for each.

## Method

Find the closest prior case; build a mod in each game exposing state over a local socket; define the contract of exchanged messages; render the other game's view or entities; log progress in a modding log; test both directions.

## Expected artifact

Two mods plus a bridge contract.

## Check

Both games show consistent state during a recorded session.

## Failure clue

Latency causing desync; one side assuming the other's coordinate units.

## Provenance

rehan-remade/universal-modder .agents/skills/mashup-mods/SKILL.md, examples/minecraft-*-passthrough/

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:build-a-cross-game-passthrough-mashup-exchanging-state provenance names 'rehan remade universal modder'
