# Log agent edits as a replayable recipe and diff exports

Method · `method:log-agent-edits-as-a-replayable-recipe-and-diff-exports`

Record every tool call an agent makes on an asset as a JSON-lines recipe, replay it in CI, and require byte-identical exports.

- Source: https://github.com/marmikshah/atelier/blob/e826dff60667000b23e212fade89e1267231dd50/README.md
- First published 2026-06-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/marmikshah/atelier)

## When to use

Agents edit an asset through tool calls and you need to reproduce or audit the result.

## Decide

Make the recipe, not the binary file, the source of truth.

## Inputs

Editor exposing deterministic tool calls; JSONL log; CI runner.

## Method

Append each call with arguments to a recipe file; in CI replay the recipe from empty and export; diff bytes against the committed export.

## Expected artifact

recipe.jsonl plus export that replays identically.

## Check

Byte-for-byte diff of replayed export versus stored export.

## Failure clue

Diffs from timestamps, random seeds or float formatting in the exporter.

## Provenance

repo:marmikshah/atelier; saved reference

## Links

- uses [Atelier](../repo/marmikshah--atelier.md) (`repo:marmikshah/atelier`): method:log-agent-edits-as-a-replayable-recipe-and-diff-exports provenance names 'marmikshah atelier'
