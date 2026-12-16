# System prompt byte-budget snapshot test

Verifier · `verifier:system-prompt-byte-budget-snapshot`

Byte snapshots of the whole agent system prompt for measured install shapes, with per-section budgets and a check that the cached prefix stays identical when session facts change.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/src/agents/system-prompt.inventory-snapshot.test.ts
- Also called: prompt budget test, prompt snapshot
- 'prompt snapshot' also names, in rank order: `method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume`

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): verifier:system-prompt-byte-budget-snapshot locator names 'openclaw openclaw'
- verifies [Split an agent system prompt into a cached stable prefix and a dynamic tail](../method/split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail.md) (`method:split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail`): read in openclaw/openclaw at b379392a9a8f: packages/ai/src/utils/system-prompt-cache-boundary.test.ts names 'cache boundary'
