# Before/after UI captures and a small-PR auto-merge gate

Verifier · `verifier:before-after-ui-evidence-and-small-pr-merge-gate`

A UI pull request is ready only with labelled before and after captures of the same scenario, viewport and theme; auto-merge only for ready PRs under 200 changed lines whose required approvals cover the head commit.

- Source: https://github.com/deepseek-ai/dsh-superagent-prototype/blob/main/prompts/team/delivery.md
- Also called: agent PR auto-merge rule, before after screenshot gate

## Links

- part of [dsh-superagent](../repo/deepseek-ai--dsh-superagent-prototype.md) (`repo:deepseek-ai/dsh-superagent-prototype`)
- verifies [Let an agent finish local changes and pause only at caller-breaking scope](../method/stop-agent-scope-at-caller-breaking-changes.md) (`method:stop-agent-scope-at-caller-breaking-changes`)
