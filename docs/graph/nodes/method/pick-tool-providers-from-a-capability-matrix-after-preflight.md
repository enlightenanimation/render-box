# Pick tool providers from a capability matrix after preflight

Method · `method:pick-tool-providers-from-a-capability-matrix-after-preflight`

For a multi-tool job (video, image, 3D/CAD) map each needed capability to candidate providers, run a preflight that reports what is installed or keyed, then choose by requirements, cost and offline need.

- Source: https://github.com/hkuds/cli-anything/blob/34f519533bc175d2fe287ab8316b0dd99bb9cc43/cli-hub-matrix/3d-cad/SKILL.md
- First published 2026-03-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/CLI-Anything)
- Also called: capability matrix, cli-hub matrix, provider preflight, tool routing

## When to use

A task spans several tools and the machine's installed binaries, Python modules and API keys are unknown.

## Decide

Preflight is an availability report, not a selector; provider order is documentation only; escalate to metered APIs only when keys exist or the person agrees.

## Inputs

Task intents (e.g. text.transcribe, visual.generate, mesh.repair); the matrix for the scenario.

## Method

1) Find the capability across matrices (can/search). 2) Run matrix preflight --json (exit 3 means gaps). 3) For each gap, choose an offline provider first or ask the person for the key with cost/quality notes and a skip fallback. 4) Install only the chosen providers. 5) Run the workflow.

## Expected artifact

A chosen provider per capability plus a list of gaps the person declined.

## Check

Preflight rerun shows no gaps for the chosen capabilities.

## Failure clue

Picking the first listed provider; silently calling a paid API because its key happened to be set.

## Provenance

https://github.com/HKUDS/CLI-Anything/tree/34f519533bc175d2fe287ab8316b0dd99bb9cc43/cli-hub-matrix/3d-cad/SKILL.md; cli-hub-meta-skill/SKILL.md

## Links

- part of [CLI-Anything](../repo/hkuds--cli-anything.md) (`repo:hkuds/cli-anything`): method:pick-tool-providers-from-a-capability-matrix-after-preflight provenance names 'hkuds cli anything'
