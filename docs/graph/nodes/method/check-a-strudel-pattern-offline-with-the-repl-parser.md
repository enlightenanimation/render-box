# Check a Strudel pattern offline with the REPL parser

Method · `method:check-a-strudel-pattern-offline-with-the-repl-parser`

Write a live-coded track as one Strudel expression, use built-in synths instead of fetched samples so it plays offline, and run a verdict that parses it with the REPL's own parser.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/strudel/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: live coding, mini-notation, strudel, tidalcycles
- 'strudel' also names, in rank order: `tool:strudel`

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

- implements [Strudel pattern](../format/strudel.md) (`format:strudel`): method:check-a-strudel-pattern-offline-with-the-repl-parser summary names 'strudel'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:check-a-strudel-pattern-offline-with-the-repl-parser provenance names 'autonomous ai openharness'
- requires [Strudel](../tool/strudel.md) (`tool:strudel`): method:check-a-strudel-pattern-offline-with-the-repl-parser method names 'strudel'
