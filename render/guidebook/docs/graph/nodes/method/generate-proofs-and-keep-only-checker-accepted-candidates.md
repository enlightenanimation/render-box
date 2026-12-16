# Generate proofs and keep only checker-accepted candidates

Method · `method:generate-proofs-and-keep-only-checker-accepted-candidates`

For each unproved hole, ask several models or samples for candidate proofs, check every candidate with the proof assistant, and keep the first one the checker accepts; benchmark the pipeline on fixed theorem sets.

- Source: https://github.com/jetbrains-research/coqpilot/blob/28d0cbad42db546b1250f0580838af469b622185/CHANGELOG.md
- First published 2023-09-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/JetBrains-Research/coqpilot)
- Also called: coqpilot, llm theorem proving, proof repair
- 'coqpilot' also names, in rank order: `repo:jetbrains-research/coqpilot`

## When to use

A model writes code or maths whose correctness a formal checker can decide.

## Decide

Never accept a model proof unchecked; spend samples, not trust.

## Inputs

A source file with holes, its project environment, model services.

## Method

Parse the file, find admitted goals, request candidates with goal context from each service, run each through the checker (coq-lsp), keep the first accepted, optionally feed errors back. For evaluation, run the same pipeline over workspaces with their own dependencies and save per-theorem artifacts.

## Expected artifact

Filled proofs plus a per-theorem record of attempts and results.

## Check

The checker accepts the final file; benchmark reports success rate per model and setting.

## Failure clue

Many rejected candidates on one project: wrong environment activated, so imports fail rather than proofs.

## Provenance

https://github.com/jetbrains-research/coqpilot https://github.com/jetbrains-research/coqpilot/blob/main/etc/docs/benchmark/BENCHMARKING_FRAMEWORK_GUIDE.md

## Links

- part of [CoqPilot](../repo/jetbrains-research--coqpilot.md) (`repo:jetbrains-research/coqpilot`): method:generate-proofs-and-keep-only-checker-accepted-candidates method names 'coq'

## Linked from

- [CoqPilot proof benchmark](../verifier/coqpilot-proof-benchmark.md) (`verifier:coqpilot-proof-benchmark`) verifies this
