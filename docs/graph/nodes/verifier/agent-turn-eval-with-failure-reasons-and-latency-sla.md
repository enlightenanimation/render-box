# Agent turn eval with failure reasons and latency SLA

Verifier · `verifier:agent-turn-eval-with-failure-reasons-and-latency-sla`

Scenario runner for conversational agents: per-turn first-chunk and total latency excluding rate-limit waits, one ordered failure reason per turn (transport, behaviour, actions, content, SLA), p95 SLA per bucket, optional 1-5 judge that never changes pass rate, fail-under exit code.

- Source: repo:nirholas/three.ws satellites/agent-evals/docs/metrics.md
- Also called: agent evals, latency sla eval

## Links

- verifies [Promote a model lane only on a measured eval win](../method/promote-a-model-lane-only-on-a-measured-eval-win.md) (`method:promote-a-model-lane-only-on-a-measured-eval-win`)
