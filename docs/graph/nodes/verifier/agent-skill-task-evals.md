# Agent skill task evals (evals.json)

Verifier · `verifier:agent-skill-task-evals`

A skill ships evals/evals.json: each case is a prompt, the expected output or ground truth, and checkable assertions or expected behaviours, including negative cases where the skill must not be used; a judge grades the agent transcript.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/docs/evaluating-agent-skills.mdx
- Also called: assertion-based agent eval, evals.json, expected_behavior, skill eval cases
- 'evals json' also names, in rank order: `verifier:skill-routing-eval-cases`, `verifier:per-skill-output-evals-with-assertion-lists`, `verifier:skill-eval-assertions`

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): verifier:agent-skill-task-evals locator names 'nvidia skills'
- verifies [Agent skill (SKILL.md folder)](../format/skill-md.md) (`format:skill-md`): read in abubakrchan/product-launch-motion at edbfb105382f: legacy/evals/BASELINE.md names 'skill md'

## Linked from

- [Gate an agent skill release by scan, ablation and signature](../method/gate-an-agent-skill-release-by-scan-ablate-and-sign.md) (`method:gate-an-agent-skill-release-by-scan-ablate-and-sign`) requires this
- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
- [Harbor sandboxed agent task](harbor-sandboxed-agent-task.md) (`verifier:harbor-sandboxed-agent-task`) alternative to this
- [Isolated blind pairwise skill-arm evaluation](isolated-blind-pairwise-skill-arm-eval.md) (`verifier:isolated-blind-pairwise-skill-arm-eval`) alternative to this
