# Test filter oracle: reported count equals executed tests

Verifier · `verifier:test-filter-oracle-matching-reported-and-executed-tests`

For each filter scenario, let the engine's own test runner apply the filter and require that the agent tool's reported test count equals what actually ran; exit codes separate mismatch, early stop and engine failure.

- Source: https://github.com/ivanmurzak/unity-mcp/blob/57d1c37dec42fd8e6c7058ef47d9871e2f969e5e/tests/filter-oracle/AGENTS.md
- Also called: filter oracle, test selection check, tests-run verification

## Links

- part of [Unity-MCP](../repo/ivanmurzak--unity-mcp.md) (`repo:ivanmurzak/unity-mcp`): read in ivanmurzak/unity-mcp at 57d1c37dec42: tests/filter-oracle/AGENTS.md
- uses [Unity](../tool/unity.md) (`tool:unity`): verifier:test-filter-oracle-matching-reported-and-executed-tests locator names 'unity'
