# C1 structured-output bench with greedy identity

Verifier · `verifier:speculative-decoding-greedy-identity-and-structured-output-bench`

Seven structured-output task kinds (tool call, extraction, JSON array, table copy, counting, computed CSV, free text) at about 1K and 8K tokens, run greedy; speculative or drafted decoding must reproduce the plain run's token ids exactly while speed is measured.

- Source: https://github.com/Niko1221/Strata/blob/3c18849d1ec6a9d737c05a691b0f339f502da6e5/tools/bench/c1json/mk_prompts.py
- Also called: greedy identity, json output benchmark, speculative decoding check

## Links

- part of [Strata](../repo/niko1221--strata.md) (`repo:niko1221/strata`): verifier:speculative-decoding-greedy-identity-and-structured-output-bench locator names 'niko1221 strata'
- verifies [JSON](../format/json.md) (`format:json`): verifier:speculative-decoding-greedy-identity-and-structured-output-bench summary names 'json'
