# Simulate small quantum circuits with one statevector engine

Method · `method:simulate-small-quantum-circuits-with-one-statevector-engine`

Save a circuit as JSON gates, and use one statevector engine for both the build proof and the browser view, stating the qubit-order convention and that sampling is not hardware execution.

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

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
