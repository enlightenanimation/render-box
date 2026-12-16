# Ship a ported physics library only with measured parity and contact checks

Method · `method:no-claim-without-measured-parity-for-a-physics-port`

Operating rules for an agent-built web physics port: pin upstream commit and checkpoint hash, keep core renderer-independent, never claim penetration-free or parity without numerical diffs and measured intersections, and surface NaNs and GPU validation errors.

- Source: https://github.com/scottstts/nedo-web-sim/blob/444eb5381fad94e91637a2be6efe8b451920290c/.agents/AGENTS.md
- First published 2026-12-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/scottstts/NeDO-Web-Sim)
- Also called: honest engineering contract, numerical parity, webgpu physics port
- 'numerical parity' also names, in rank order: `method:validate-a-distilled-generator-against-its-reference-at-widening-scope`

## When to use

An agent ports a research simulator to WebGPU or the web.

## Decide

Every capability claim needs an automated test and a measured result on named hardware; untested platforms are stated as untested.

## Inputs

Upstream reference code and weights with hashes, parity fixtures.

## Method

1. Pin provenance. 2. Port with CPU reference. 3. Parity-test network outputs and energies against fixtures. 4. Run browser WebGPU parity and contact tests. 5. Benchmark and publish numbers with hardware.

## Expected artifact

A library whose README claims are each backed by a test.

## Check

CPU and WebGPU results agree within tolerance on the parity fixture.

## Failure clue

Silent NaN masking or dropped contacts hide a divergence.

## Provenance

scottstts/nedo-web-sim .agents/AGENTS.md, tests/

## Links

- part of [NeDO Web Sim](../repo/scottstts--nedo-web-sim.md) (`repo:scottstts/nedo-web-sim`): method:no-claim-without-measured-parity-for-a-physics-port provenance names 'scottstts nedo web sim'
