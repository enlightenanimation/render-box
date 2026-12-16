# Hash the inputs each artifact reads to mark staleness

Method · `method:hash-the-inputs-each-artifact-reads-to-mark-staleness`

Stamp every generated prompt or media artifact with a hash of exactly the inputs it read, and verify with the same narrowed input set, so changes mark only truly affected artifacts stale.

- Source: https://github.com/openstory-so/openstory/blob/27df9b25ff10ead41eb4c17d7fb844a011f80af0/docs/architecture/workflow-snapshots-and-content-hash-staleness.md
- First published 2025-08-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/openstory-so/openstory)
- Also called: content hash, dependency graph, regenerate only changed, staleness
- 'dependency graph' also names, in rank order: `op:graphviz.render`

## When to use

A pipeline (script to scenes to shot prompts to images to motion) shows false out-of-sync marks or misses real ones.

## Decide

Narrow each hash to what can change that artifact; stamp and verify must hash the same set.

## Inputs

Dependency graph of inputs to artifacts.

## Method

Draw which input change makes which artifact stale; per artifact define the narrowed input view; compute digest at generation (stamp) and at check (verify) from the same view; fix sites that differ.

## Expected artifact

Artifacts with input digests; a staleness map.

## Check

A brand-new sequence shows nothing stale; editing one character stales only shots naming it.

## Failure clue

Everything stale after creation because stamp and verify read different inputs.

## Provenance

github.com/openstory-so/openstory docs/architecture/prompt-staleness-dependency-graph.md

## Links

- part of [OpenStory](../repo/openstory-so--openstory.md) (`repo:openstory-so/openstory`): method:hash-the-inputs-each-artifact-reads-to-mark-staleness provenance names 'openstory so openstory'
