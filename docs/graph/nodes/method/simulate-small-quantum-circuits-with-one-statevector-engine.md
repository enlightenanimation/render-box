# Simulate small quantum circuits with one statevector engine

Method · `method:simulate-small-quantum-circuits-with-one-statevector-engine`

Save a circuit as JSON gates, and use one statevector engine for both the build proof and the browser view, stating the qubit-order convention and that sampling is not hardware execution.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/quantum-studio/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: bloch sphere, quantum circuit, statevector

## When to use

Explain or check a small quantum circuit.

## Decide

Never reimplement the math in a second place; q0 is the rightmost basis bit.

## Inputs

circuit.json (qubits, gates).

## Method

Edit gates; rebuild; read amplitudes and probabilities; note entangled qubits can show zero-length local Bloch vectors.

## Expected artifact

circuit.json and generated index.html.

## Check

Known states (Bell, GHZ) give the expected amplitudes.

## Failure clue

Bit-order confusion, claiming sampled counts came from hardware.

## Provenance

github.com/autonomous-ai/openharness store/agents/quantum-studio

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:simulate-small-quantum-circuits-with-one-statevector-engine provenance names 'autonomous ai openharness'
