# Build the screenshot loop first, then gate module waves with critics

Method · `method:build-the-screenshot-loop-first-then-gate-module-waves-with-critics`

One prompt for a large agent build: write the architecture contract, build a headless screenshot tool before features, fan out module builders in dependency waves, and gate each module with a non-coding critic scoring against references.

- Source: https://github.com/rawprogress/fable-cities/blob/aea8b1035030952555395de0c1de14ba693a1427/PROMPT.md
- First published 2026-09-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/rawprogress/fable-cities)
- Also called: critic agent, multi-agent game build, ultracode, verification loop
- 'critic agent' also names, in rank order: `method:critic-agent-that-judges-against-owner-standards-but-never-authorises`
- 'verification loop' also names, in rank order: `method:iterate-until-verified`

## When to use

A multi-agent team builds a large visual program (game, 3D app) from an empty folder.

## Decide

Interfaces and verification tooling come before any feature; critics who write no code decide pass/fail against real reference screenshots.

## Inputs

Goal and quality bar, reference screenshots, module list with dependencies, performance budget.

## Method

Write ARCHITECTURE.md (folders, data model, APIs, events, units, seeded RNG, budgets, asset licence); build a headless browser tool that sets camera preset and time and writes PNG plus a JSON log of errors, fps and draw calls; give each module a showcase mode; run builders per wave, one integrator owning shared core; after each round a critic screenshots at several times and zooms and scores 0-10 vs reference; below threshold the builder gets ranked issues, up to N rounds; persist scores to a status file and resume from the weakest module; final blind A/B judging.

## Expected artifact

A running app, per-module scores and a status file.

## Check

Critic scores at or above threshold with zero console errors; blind judges' verdicts recorded honestly.

## Failure clue

Agents reporting success without screenshots, several agents editing core, inflated scores.

## Provenance

repo:rawprogress/fable-cities PROMPT.md

## Links

- part of [fable-cities](../repo/rawprogress--fable-cities.md) (`repo:rawprogress/fable-cities`): method:build-the-screenshot-loop-first-then-gate-module-waves-with-critics provenance names 'rawprogress fable cities'
- uses [three](../tool/three.md) (`tool:three`): read in rawprogress/fable-cities at aea8b1035030: ARCHITECTURE.md names 'three'
