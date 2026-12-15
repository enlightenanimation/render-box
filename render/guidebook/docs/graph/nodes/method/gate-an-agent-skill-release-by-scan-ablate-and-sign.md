# Gate an agent skill release by scan, ablation and signature

Method · `method:gate-an-agent-skill-release-by-scan-ablate-and-sign`

Release a skill only after a security scan, a catalogue overlap check, a with/without-skill live eval showing it helps, a reviewed skill card, and a detached signature consumers verify.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/docs/agent-skill-trust-pipeline.mdx
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: skill release checklist, skill signing, skill trust pipeline

## When to use

Publishing or accepting a SKILL.md bundle or plugin into a shared catalogue.

## Decide

Ship only if scan findings in scope are fixed or justified, the live eval verdict passes, and the signature matches; a safe skill that does not improve the agent is not ready.

## Inputs

Skill directory with SKILL.md, evals/evals.json with negative cases, scripts and references.

## Method

1) Narrow purpose and explicit triggers. 2) Write evals.json. 3) Run schema, licence, PII, Unicode and security scan on the staged scope. 4) Check semantic overlap with existing skills. 5) Run the task set with and without the skill. 6) Fill the skill card. 7) Sign the directory; verify before install.

## Expected artifact

Scan report, overlap report, BENCHMARK.md with per-dimension scores, skill card, detached signature file.

## Check

BENCHMARK.md shows at least one agent passing every dimension; signature verifies on the installed copy.

## Failure clue

No evals.json means the live tier is skipped and the report has no results; a skill can pass security and still lower agent scores.

## Provenance

NVIDIA/skills docs/agent-skill-trust-pipeline.mdx and docs/evaluating-agent-skills.mdx @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:gate-an-agent-skill-release-by-scan-ablate-and-sign method names 'skills'
- requires [Agent skill task evals (evals.json)](../verifier/agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`): method:gate-an-agent-skill-release-by-scan-ablate-and-sign inputs names 'evals json'
- uses [Skill with-and-without ablation (SkillEvaluator Tier 3)](../verifier/skill-with-and-without-ablation.md) (`verifier:skill-with-and-without-ablation`): method:gate-an-agent-skill-release-by-scan-ablate-and-sign expected_artifact names 'benchmark md'
