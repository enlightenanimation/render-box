# Trace input to observable result before rebuilding a game behaviour

Method · `method:trace-input-to-observable-result-before-rebuilding-game-behavior`

Scope each claim to object, build, state and output; follow input, computation, state update, write-back and visible result in the target; only then write a reconstruction and compare it against target evidence.

- Source: https://github.com/GF007/game-rebuild-kit/blob/ad55de4b0d4ea682a4cb7c620ab6edb49575dffd/skills/game-analysis/SKILL.md
- First published 2026-11-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/GF007/game-rebuild-kit)
- Also called: game analysis skill, game reverse engineering, reconstruction contract
- 'game reverse engineering' also names, in rank order: `repo:gf007/game-rebuild-kit`

## When to use

Reproducing a game's logic, animation, physics or rendering from a shipped build.

## Decide

Names are clues, not identity; code or asset presence proves availability, not execution.

## Inputs

Target build and access (emulator, debugging), the requested deliverable and acceptance level.

## Method

Confirm the target identity and version. Define a testable question per behaviour. With runtime access, narrow from the selected object and effective bindings; otherwise follow stable references and mark runtime selection unresolved. Trace the chain to the observable result and mark missing links. Write a contract of inputs, operations, outputs, state and conditions, then build and compare the reconstruction against target captures.

## Expected artifact

A per-behaviour contract plus a reconstruction checked against target evidence.

## Check

Reconstruction output matches target captures under the same inputs and state.

## Failure clue

A behaviour copied from a found asset that is never executed.

## Provenance

GF007/game-rebuild-kit skills/game-analysis/SKILL.md @ad55de4

## Links

- part of [game-rebuild-kit](../repo/gf007--game-rebuild-kit.md) (`repo:gf007/game-rebuild-kit`): method:trace-input-to-observable-result-before-rebuilding-game-behavior provenance names 'gf007 game rebuild kit'
