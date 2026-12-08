# Write CircuitJS netlists checked by the simulator's own parser

Method · `method:write-circuitjs-netlists-checked-by-the-simulators-own-parser`

Author analog/digital circuits in CircuitJS1 plain-text format (options header, element lines on a 16-px grid, scopes, sliders) and run a verdict that parses it as the simulator does, since bad lines vanish silently.

- Also called: circuit simulation, circuitjs text format, falstad circuit

## When to use

A person wants to see a circuit work: filter, rectifier, oscillator, amplifier, logic.

## Decide

Set the time step and iterations so the behaviour is watchable; keep nodes on the grid so wires connect.

## Inputs

Circuit intent, component values.

## Method

Write the $ header first; one element per line with endpoints on the grid; add a scope line for the signal of interest and sliders for tunables; run the verdict; fix unconnected nodes and unknown codes it reports.

## Expected artifact

circuit.txt that loads in CircuitJS with a scope trace.

## Check

Verdict finds no dropped lines and no floating nodes; scope shows the expected waveform.

## Failure clue

A missing element with no error (tokenizer skipped the line), off-grid endpoints that do not join.

## Provenance

github.com/autonomous-ai/openharness store/agents/circuitjs

## Links

- implements [CircuitJS circuit text](../format/circuitjs-text.md) (`format:circuitjs-text`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [CircuitJS1](../tool/circuitjs.md) (`tool:circuitjs`)
