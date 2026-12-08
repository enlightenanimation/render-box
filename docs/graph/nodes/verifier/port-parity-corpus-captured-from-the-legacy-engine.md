# Parity corpus captured from the legacy engine

Verifier · `verifier:port-parity-corpus-captured-from-the-legacy-engine`

When rewriting a render engine, generate synthetic projects per feature group, capture frames, float frames and evaluation dumps from the shipped legacy app, and gate the new engine to be at least as close to the reference as legacy; shared JSON vectors generated from the reference implementation check native and WASM builds.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/docs/engine/corpus.md
- Also called: engine rewrite gate, legacy parity corpus, reference vectors, wasm native identity

## Links

- alternative to [Backend op parity against CPU reference](backend-op-parity-against-cpu-reference.md) (`verifier:backend-op-parity-against-cpu-reference`): captures from a whole legacy app, not one op
- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`)
