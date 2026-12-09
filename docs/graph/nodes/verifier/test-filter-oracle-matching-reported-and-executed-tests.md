# Test filter oracle: reported count equals executed tests

Verifier · `verifier:test-filter-oracle-matching-reported-and-executed-tests`

For each filter scenario, let the engine's own test runner apply the filter and require that the agent tool's reported test count equals what actually ran; exit codes separate mismatch, early stop and engine failure.

- Also called: filter oracle, test selection check, tests-run verification

## Links

- part of [Unity-MCP](../repo/ivanmurzak--unity-mcp.md) (`repo:ivanmurzak/unity-mcp`)
- requires [Unity](../tool/unity.md) (`tool:unity`)
