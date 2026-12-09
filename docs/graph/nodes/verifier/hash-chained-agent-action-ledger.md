# Hash-chained agent action ledger verification

Verifier · `verifier:hash-chained-agent-action-ledger`

Each agent action is appended to a ledger whose entries chain by hash (optionally signed); verification replays a window of the chain to prove nothing was altered or removed.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/provenance-mcp/plugins/provenance-mcp/skills/agent-provenance/SKILL.md
- Also called: audit trail, provenance ledger

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`)
- verifies [Preflight agent tool calls through a layered guard chain that reports blind spots](../method/preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots.md) (`method:preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots`)

## Linked from

- [Preflight agent tool calls through a layered guard chain that reports blind spots](../method/preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots.md) (`method:preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots`) uses this
