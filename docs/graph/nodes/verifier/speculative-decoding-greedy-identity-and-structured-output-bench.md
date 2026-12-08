# C1 structured-output bench with greedy identity

Verifier · `verifier:speculative-decoding-greedy-identity-and-structured-output-bench`

Seven structured-output task kinds (tool call, extraction, JSON array, table copy, counting, computed CSV, free text) at about 1K and 8K tokens, run greedy; speculative or drafted decoding must reproduce the plain run's token ids exactly while speed is measured.

- Source: https://github.com/Niko1221/Strata/tree/main/tools/bench/c1json
- Also called: greedy identity, json output benchmark, speculative decoding check

## Links

- part of [Strata](../repo/niko1221--strata.md) (`repo:niko1221/strata`)
- verifies [JSON](../format/json.md) (`format:json`)
