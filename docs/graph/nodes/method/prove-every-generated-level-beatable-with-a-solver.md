# Prove every generated level beatable with a solver

Method · `method:prove-every-generated-level-beatable-with-a-solver`

Treat a level as done only when an automated solver finds a route with the game's real movement rules.

- Source: https://github.com/nearbycoder/jeste/blob/bca7cd1c2b8f480ffd397b80b713e1f1fd3d3be7/README.md
- Status: proposed
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/nearbycoder/Jeste)
- Also called: prove every generated level beatable with a solver

## When to use

Levels, rooms or puzzles are generated or edited by a program or an agent.

## Decide

Treat a level as done only when an automated solver finds a route with the game's real movement rules.

## Inputs

Level data; movement and physics rules of the game.

## Method

Run a search solver over the player state space using the same movement code as the game; store the found route; reject or send back levels with no route; keep the route as a replayable ghost.

## Expected artifact

Per-level proven route file and a pass or fail list.

## Check

Replay the stored route in the real engine and confirm it reaches the exit.

## Failure clue

Solver uses simplified physics and passes rooms the real game cannot clear.

## Provenance

repo:nearbycoder/jeste; saved reference

## Linked from

- [Jeste](../repo/nearbycoder--jeste.md) (`repo:nearbycoder/jeste`) implements this
