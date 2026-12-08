# Check a Strudel pattern offline with the REPL parser

Method · `method:check-a-strudel-pattern-offline-with-the-repl-parser`

Write a live-coded track as one Strudel expression, use built-in synths instead of fetched samples so it plays offline, and run a verdict that parses it with the REPL's own parser.

- Also called: live coding, mini-notation, strudel, tidalcycles

## When to use

A beat, groove or loop is wanted in a hot-swapping REPL.

## Decide

Prefer synths over sample maps; never import modules.

## Inputs

Track idea, tempo.

## Method

Write track.strudel as one expression with stacked patterns; check after every save; listen for musical quality separately.

## Expected artifact

track.strudel and .harness/verdict.json.

## Check

Parser accepts; no remote sample sources.

## Failure clue

Silent track because samples need the network; import statements.

## Provenance

github.com/autonomous-ai/openharness store/agents/strudel

## Links

- implements [Strudel pattern](../format/strudel.md) (`format:strudel`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [Strudel](../tool/strudel.md) (`tool:strudel`)
