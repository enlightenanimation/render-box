# Launch-config golden snapshot per machine class

Verifier · `verifier:launch-config-golden-snapshot-per-machine-class`

For every machine class, model set and entry point, record the exact engine launch command with fake hardware, empty model files, stub engine and scratch home; any difference fails until the golden files are rewritten and the diff reviewed.

- Source: https://github.com/Niko1221/Strata/tree/main/terminal/tests/snapshot
- Also called: config snapshot test, golden launch config, hardware-free test

## Links

- part of [Strata](../repo/niko1221--strata.md) (`repo:niko1221/strata`)
