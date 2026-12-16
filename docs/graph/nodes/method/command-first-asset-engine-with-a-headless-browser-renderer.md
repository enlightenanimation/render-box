# Command-first asset engine with a headless browser renderer

Method · `method:command-first-asset-engine-with-a-headless-browser-renderer`

Every feature of an AI-driven 3D and pixel-art asset tool is a registered command; the engine owns scene JSON and never draws; a hidden browser renders and exports.

- Source: https://github.com/jackdamnielzz/asset-forge/blob/842e2166b1ccc04255d2cc628dcddfe6f00d9a2a/CLAUDE.md
- First published 2026-10-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/jackdamnielzz/asset-forge)
- Also called: AI-controllable tool, OpenAPI, command registry, llms.txt

## When to use

Building a creative tool an agent must fully control.

## Decide

No UI-only behaviour; publish commands as llms.txt, OpenAPI and live JSON schemas.

## Inputs

Command registry, scene JSON, viewer page.

## Method

Implement each feature as a command with an input schema; the UI and agents both call commands; render and export through a headless browser role of the viewer; check exports load in a game engine.

## Expected artifact

An API where every visible action is scriptable.

## Check

Smoke tests drive commands; exported assets load in Godot.

## Failure clue

Features reachable only by clicking.

## Provenance

jackdamnielzz/asset-forge AGENTS.md, CLAUDE.md

## Links

- part of [Asset Forge](../repo/jackdamnielzz--asset-forge.md) (`repo:jackdamnielzz/asset-forge`): method:command-first-asset-engine-with-a-headless-browser-renderer provenance names 'jackdamnielzz asset forge'
- uses [godot](../tool/godot.md) (`tool:godot`): method:command-first-asset-engine-with-a-headless-browser-renderer check names 'godot'
