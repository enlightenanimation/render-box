# Author a branching playable as nodes that emit declared signals over shared state

Method · `method:author-a-branching-playable-as-signal-emitting-nodes-over-shared-state`

A playable is a graph of HTML/JS nodes that mount from shared state and emit only declared outcome signals, each carrying a one-line condition kept in sync with code.

- Source: https://github.com/whitetowerai/ohmygame/blob/12f7e671c7db48ec2e55f2d1d1e81435d21e82ed/test/fixtures/story-guides/AGENTS.md
- First published 2026-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/WhiteTowerAI/ohmygame)
- Also called: branching narrative, interactive fiction, playable nodes

## When to use

An agent builds or edits an interactive branching experience with saved progress.

## Decide

Cross-node or saved facts become top-level variables with initial values and descriptions; per-node progress stays in node code.

## Inputs

Graph file, assets, node sources.

## Method

Declare state variables; write each node to mount from initial state; branch by reading state and emitting different signals; wire navigation edges; update descriptions with logic.

## Expected artifact

A graph project every node of which previews from a new game.

## Check

Every node renders sensibly from initial state; every emitted signal is declared.

## Failure clue

Navigation-critical state kept only in the DOM breaks on reload.

## Provenance

https://github.com/whitetowerai/ohmygame/blob/12f7e671c7db48ec2e55f2d1d1e81435d21e82ed/test/fixtures/story-guides/AGENTS.md

## Links

- part of [OhMyGame](../repo/whitetowerai--ohmygame.md) (`repo:whitetowerai/ohmygame`): method:author-a-branching-playable-as-signal-emitting-nodes-over-shared-state provenance names 'whitetowerai ohmygame'
