# Skill with-and-without ablation (SkillEvaluator Tier 3)

Verifier · `verifier:skill-with-and-without-ablation`

Real agents run the same task set twice in a sandbox, with and without the skill loaded; security, correctness, discoverability, effectiveness and efficiency are scored in both conditions and published as BENCHMARK.md with a pass verdict.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/docs/evaluating-agent-skills.mdx
- Also called: BENCHMARK.md, SkillEvaluator, baseline vs with skill, skill uplift eval

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- requires [Agent skill task evals (evals.json)](agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`)
- verifies [Agent skill (SKILL.md folder)](../format/skill-md.md) (`format:skill-md`)

## Linked from

- [Validate a skill with a clean-room tester agent](../method/clean-room-skill-validation-run.md) (`method:clean-room-skill-validation-run`) alternative to this
- [Gate an agent skill release by scan, ablation and signature](../method/gate-an-agent-skill-release-by-scan-ablate-and-sign.md) (`method:gate-an-agent-skill-release-by-scan-ablate-and-sign`) requires this
- [Test a skill red-green with pressure scenarios on subagents](../method/test-a-skill-red-green-with-pressure-scenarios-on-subagents.md) (`method:test-a-skill-red-green-with-pressure-scenarios-on-subagents`) uses this
- [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`) uses this
