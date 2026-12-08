# Agent skill task evals (evals.json)

Verifier · `verifier:agent-skill-task-evals`

A skill ships evals/evals.json: each case is a prompt, the expected output or ground truth, and checkable assertions or expected behaviours, including negative cases where the skill must not be used; a judge grades the agent transcript.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/docs/evaluating-agent-skills.mdx
- Also called: assertion-based agent eval, evals.json, expected_behavior, skill eval cases

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- verifies [Agent skill (SKILL.md folder)](../format/skill-md.md) (`format:skill-md`)

## Linked from

- [Gate an agent skill release by scan, ablation and signature](../method/gate-an-agent-skill-release-by-scan-ablate-and-sign.md) (`method:gate-an-agent-skill-release-by-scan-ablate-and-sign`) requires this
- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
- [Harbor sandboxed agent task](harbor-sandboxed-agent-task.md) (`verifier:harbor-sandboxed-agent-task`) alternative to this
- [Isolated blind pairwise skill-arm evaluation](isolated-blind-pairwise-skill-arm-eval.md) (`verifier:isolated-blind-pairwise-skill-arm-eval`) alternative to this
- [Skill with-and-without ablation (SkillEvaluator Tier 3)](skill-with-and-without-ablation.md) (`verifier:skill-with-and-without-ablation`) requires this
