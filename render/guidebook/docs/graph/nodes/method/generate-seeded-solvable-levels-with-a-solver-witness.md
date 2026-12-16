# Generate seeded solvable levels with a solver witness

Method · `method:generate-seeded-solvable-levels-with-a-solver-witness`

Generate levels or cases from a versioned seeded generator, validate reachability over position and inventory with the real rules, retry a few times deterministically, fall back to a prevalidated case, and keep a solver's action sequence as the witness.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/ga-procedural-content/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: level generator, proc gen validation, procedural levels, seeded generation, solvability check

## When to use

Variation is needed but every generated level must be playable and replayable from its seed.

## Decide

Generate plain data from the descriptor; reject candidates whose search hits its cap as unknown; never ship without a witness.

## Inputs

Authored reference level, decision to preserve, two varying parameters, generator version and seed.

## Method

Place required beats and dependencies first (route, locks, resources), then branches and dressing. Validate with search over position plus keys, budget and flags (and time if timed). Allow up to eight deterministic attempts, then a versioned fallback; log fallback rate. Run a solver through the shipped rules to a terminal result and store seed, actions and outcome.

## Expected artifact

Generated level data plus witness records.

## Check

Invariant table: first move legal, gates openable in order, both routes matter, a deciding rule changes the outcome on replay.

## Failure clue

Flood-fill used where one-use keys matter; render or locale calls inside generation; hidden spec visible to the player.

## Provenance

HKUDS/Game-Anything harness/skills/ga-procedural-content/SKILL.md, ga-level-design/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:generate-seeded-solvable-levels-with-a-solver-witness provenance names 'hkuds game anything'
- uses [Ship one deterministic rule kernel for browser play and headless RL](ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl.md) (`method:ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl`): read in hkuds/game-anything at a53cb0a3939c: harness/skills/ga-level-design/examples/ridge-dispatch/design/levels.json, harness/skills/ga-level-design/examples/ridge-dispatch/ga.json, harness/skills/ga-level-design/examples/ridge-dispatch/game/data/levels.json and 7 more
