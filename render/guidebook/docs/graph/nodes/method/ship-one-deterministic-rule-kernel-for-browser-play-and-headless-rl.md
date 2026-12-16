# Ship one deterministic rule kernel for browser play and headless RL

Method · `method:ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl`

Run the same deterministic rules module in the browser game and in a headless environment with seat observations, legal masks, seeded tasks, splits and a verify function, so agents can train and be scored on the shipped game.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/agent-api/docs/RL_STANDARD.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: browser game kernel, game rl environment, headless game, legal action mask, seeded tasks

## When to use

A browser game should also serve as an agent benchmark or training environment.

## Decide

Keep rules free of rendering, wall time and input; expose observe, legal, task, setup, apply and verify; keep hidden information with the host.

## Inputs

Rules, action ids and parameters, seat mode, task generator, difficulty levels.

## Method

Implement rules in one kernel used by both runtimes. observe(state, seat) returns only that seat's view and legal mask; a counterfactual varies hidden information to test leaks. task(seed, split, difficulty) builds a case; verify returns success, outcome and a finite score; reconcile rewards with score. Use disjoint seed ranges for train, validation, heldout and showcase. Compare policies from legal random to an informed baseline.

## Expected artifact

Game package with a headless environment and baseline policies.

## Check

Browser and headless replays of the same seed and actions give the same state; leak test passes; reward cannot be farmed by waiting or undoing.

## Failure clue

Wall-clock or Math.random inside rules; hidden clues in histories; reward that rises without progress.

## Provenance

HKUDS/Game-Anything harness/skills/ga-environment/SKILL.md, ga-build/SKILL.md, ga-physics-tuning/SKILL.md, harness/agent-api/docs/

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl provenance names 'hkuds game anything'

## Linked from

- [Generate seeded solvable levels with a solver witness](generate-seeded-solvable-levels-with-a-solver-witness.md) (`method:generate-seeded-solvable-levels-with-a-solver-witness`) uses this
