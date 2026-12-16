# Agent turn eval with failure reasons and latency SLA

Verifier · `verifier:agent-turn-eval-with-failure-reasons-and-latency-sla`

Scenario runner for conversational agents: per-turn first-chunk and total latency excluding rate-limit waits, one ordered failure reason per turn (transport, behaviour, actions, content, SLA), p95 SLA per bucket, optional 1-5 judge that never changes pass rate, fail-under exit code.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/satellites/agent-evals/docs/metrics.md
- Also called: agent evals, latency sla eval

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): graph-locators.json: definition read in nirholas/three.ws at 3c76d2481b49acd7e9072aab8da4246ec7d6ea6e, satellites/agent-evals/docs/metrics.md
