# Build a verified visual explainer with two engines

Method · `method:build-a-verified-visual-explainer-with-two-engines`

Route a topic to a 3D CAD-style engine (physical objects) or a 2D conceptual engine (algorithms, systems), ground real machines in verified specs, write a pure simulation model with tests, and pass headless visual QA plus two fresh-context reviewers.

- Source: https://github.com/aaryan1524/visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/README.md
- Licence: MIT
- First published 2026-11-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/Aaryan1524/Visualize)
- Also called: claims test, explainer figure, fresh context verifier, visualize skill, voice-guided explainer
- 'explainer figure' also names, in rank order: `method:explain-a-concept-as-a-crafted-isometric-physical-object`

## When to use

Someone asks for an object, machine, algorithm or paper to be explained visually, step by step.

## Decide

Physical things go to the 3D engine, concepts to the 2D engine; read the closest golden example scene before writing.

## Inputs

Topic, 3-5 verified operating numbers for real machines.

## Method

Scaffold; record verified architecture and numbers at the top of the model; write simModel(params, variant, t) with unit tests and claims tests; write a compact scene from locked primitives; script 5-7 steps with at most two callouts; run headless Chrome visual QA; run two read-only fresh-context verifiers (concept/physics and visual design); then record voiceover.

## Expected artifact

One offline HTML page with player, narration and try-it challenges.

## Check

Model and claims tests pass, visual QA passes, both verifiers sign off.

## Failure clue

A symmetric textbook layout invented from memory for a real machine; callouts colliding.

## Provenance

aaryan1524/visualize SKILL.md, examples/*/claims.test.mjs

## Links

- part of [Visualize](../repo/aaryan1524--visualize.md) (`repo:aaryan1524/visualize`): method:build-a-verified-visual-explainer-with-two-engines provenance names 'aaryan1524 visualize'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- verifies [HTML](../format/html.md) (`format:html`): method:build-a-verified-visual-explainer-with-two-engines expected_artifact names 'html'

## Linked from

- [Explainer reader-benefit eval](../verifier/explainer-reader-benefit-eval.md) (`verifier:explainer-reader-benefit-eval`) verifies this
