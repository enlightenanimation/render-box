# Balance a game economy with resource ledgers and paired replays

Method · `method:balance-a-game-economy-with-resource-ledgers-and-paired-replays`

Write a ledger of every source, sink, cap and timing per scarce resource, reconcile it on logged turns, and find dominant or dead choices with restricted policies and paired replays from the same state.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/ga-economy-balance/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: dominant strategy, economy tuning, game balance, paired replay, resource ledger
- 'dominant strategy' also names, in rank order: `method:audit-a-game-concept-for-dominant-policies-and-unreachable-goals`

## When to use

One action dominates, a resource stops mattering, or an early lead decides the match.

## Decide

Change authored knobs, never sourced rules, and only after a probe shows which choice disappears.

## Inputs

Logged play traces, resource list, policies to compare.

## Method

Per resource record unit, interval, start, every source and sink, caps. Reconcile end = start + in - out - cap loss each turn and log min/median/max at checkpoints, unaffordable and capped counts, recovery after one mistake. Probe symptoms with a policy that always takes a move, or a replay with one forgone investment from the same early state; inspect the first knob the probe table names.

## Expected artifact

Ledger table, paired replay results, tuned knob values.

## Check

Each intended strategy wins in at least one reachable case; ledger reconciles exactly.

## Failure clue

A free production cycle with net surplus; balancing by editing a domain constant.

## Provenance

HKUDS/Game-Anything harness/skills/ga-economy-balance/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:balance-a-game-economy-with-resource-ledgers-and-paired-replays provenance names 'hkuds game anything'
