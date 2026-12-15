# Ship a game mechanic as a card with replay cases

Method · `method:ship-a-game-mechanic-card-with-replay-cases`

Package one casual-game mechanic as a card: core loop in one line, input, end condition, tunable groups, event names, a settings file with presets, a rules file and recorded replays checked by a standalone resolver.

- Source: https://github.com/nexu-io/opengame/blob/9c3754a931cd9733df3e8177aed914b1a8eb9301/templates/mechanics/comet-guard/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: core loop, difficulty preset, mechanic card, replay resolver

## When to use

An agent remixes or composes a browser game and needs a mechanic it can retune and trust.

## Decide

Map plain requests (more room for mistakes) to named presets; expose host integration only through declared events.

## Inputs

Mechanic rules, input scheme, numeric tunables, a few recorded play sessions.

## Method

Write front matter with title, category, players, input, core loop as arrow-separated steps, end condition, tunable groups and event names; keep numbers in a settings JSON with presets, state and event payloads in a rules JSON, and replays in a replay JSON; ship a resolver script that re-runs each replay and compares outcomes.

## Expected artifact

A mechanic folder whose replays pass under the resolver after any tuning.

## Check

Run the resolver: every recorded case reproduces its recorded outcome.

## Failure clue

Tuning a number in code instead of the settings file, so presets and replays diverge.

## Provenance

nexu-io/opengame templates/mechanics/*/SKILL.md (14 cards)

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:ship-a-game-mechanic-card-with-replay-cases provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0

## Linked from

- [Mechanic replay resolver](../verifier/mechanic-replay-resolver.md) (`verifier:mechanic-replay-resolver`) verifies this
