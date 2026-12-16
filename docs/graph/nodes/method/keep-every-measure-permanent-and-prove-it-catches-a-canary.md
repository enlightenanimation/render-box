# Keep every measure as a permanent lab command that must catch a planted canary

Method · `method:keep-every-measure-permanent-and-prove-it-catches-a-canary`

Every check an agent writes becomes a named lab command, never a throwaway probe, and ships with a canary variant (a deliberately broken case such as a loop seam shifted 37 ms) that it must flag; runs are scoped to files changed.

- Source: https://github.com/VictorZakharov/last-stand/blob/49194ec6a0f53982a12d318800dc8c22570d6f83/tools/lab/AGENTS.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/VictorZakharov/last-stand)
- Also called: canary check, measurement harness, permanent probes

## When to use

An agent needs to measure game, render or audio behaviour to prove a fix.

## Decide

A check that cannot catch its canary measured nothing; keep it permanent so the next change reuses it.

## Inputs

The behaviour to measure, a way to plant a known fault.

## Method

Write the measure as a lab command with its page-side and node-side modules; verify the state it measures actually happened; add a canary variant it must fail; profile and trim the run to minutes; while iterating run only the checks the changed files touch; run the whole suite once before a push.

## Expected artifact

A lab command with a verdict and a canary result.

## Check

Canary run fails, real run passes.

## Failure clue

A measure reports pass on the canary too, meaning it never observed the state.

## Provenance

https://github.com/VictorZakharov/last-stand/blob/main/tools/lab/AGENTS.md ; tools/lab/examples/ ; tools/music/AGENTS.md

## Links

- part of [last-stand](../repo/victorzakharov--last-stand.md) (`repo:victorzakharov/last-stand`): method:keep-every-measure-permanent-and-prove-it-catches-a-canary provenance names 'victorzakharov last stand'
