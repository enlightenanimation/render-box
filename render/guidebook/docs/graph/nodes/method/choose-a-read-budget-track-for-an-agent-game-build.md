# Choose a read-budget track for an agent game build

Method · `method:choose-a-read-budget-track-for-an-agent-game-build`

Before an agent builds a game, pick a fast track (read one start guide) or a full track (at most two matched references and one brief plan) from triggers such as real-time 3D or many generated assets.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/skills/openmotion-game/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: agent context budget, fast track, full track, read budget

## When to use

An agent with a large reference library tends to bulk-read and stall.

## Decide

Default to the fast track; upgrade only on named triggers; load each deep reference strictly on demand from a trigger table.

## Inputs

User brief, detected genre, orientation, asset count.

## Method

Rank priorities (safety, IP, runtime and spend first; then user intent; then craft; then speed); choose the track; decide unspecified defaults without questionnaires; build, validate and playtest at most twice; present the playable result in the user's language.

## Expected artifact

A playable game with minimal reference reads.

## Check

Count references read against the track's limit.

## Failure clue

Reading every reference before writing code; asking the user about palette or difficulty.

## Provenance

nexu-io/opengame skills/openmotion-game/SKILL.md

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:choose-a-read-budget-track-for-an-agent-game-build provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
