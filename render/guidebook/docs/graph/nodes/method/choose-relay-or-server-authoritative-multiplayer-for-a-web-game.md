# Choose relay or server-authoritative multiplayer for a web game

Method · `method:choose-relay-or-server-authoritative-multiplayer-for-a-web-game`

Use a relay with automatic smoothing and object ownership for cooperative or casual shared worlds; use a server-run room module where clients send only input and the server decides moves and hits with lag compensation when cheating matters.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/src/plugins/genex/skills/genex-authoritative-multiplayer/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: lag compensation, multiplayer architecture, server authoritative

## When to use

Two or more players share a web game world.

## Decide

Competitive play (ranked PvP, shooters) gets server authority; casual co-op gets a relay with host-authoritative scores.

## Inputs

Game type, player count, latency tolerance.

## Method

Classify competitiveness; for relay: sync movement, assign object ownership, keep scores host-authoritative; for authoritative: write the room module, send inputs only, simulate on server, compensate lag for hits; test with two clients.

## Expected artifact

Multiplayer game code and, for authoritative play, a server room module.

## Check

Two-client session stays in sync; cheating a hit from the client has no effect in authoritative mode.

## Failure clue

Client-decided hits in competitive games; hand-written interpolation fighting the SDK's smoothing.

## Provenance

genex-games/genex-desktop src/plugins/genex/skills/genex-threejs-multiplayer, genex-authoritative-multiplayer, genex-recommendations/multiplayer-patterns

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:choose-relay-or-server-authoritative-multiplayer-for-a-web-game provenance names 'genex games genex desktop'
- uses [three](../tool/three.md) (`tool:three`): read in genex-games/genex-desktop at 7e79389c9dd1: src/plugins/genex-recommendations/skills/multiplayer-patterns/SKILL.md names 'three'
