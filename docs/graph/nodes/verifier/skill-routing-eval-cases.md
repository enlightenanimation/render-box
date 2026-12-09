# Skill routing and behaviour eval cases

Verifier · `verifier:skill-routing-eval-cases`

Per-skill evals.json: each case is a user prompt, the skill that should load, an expected outcome and checkable assertions, with near-miss prompts that must route elsewhere; run with and without the skill.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills
- Also called: evals.json, expected_skill, near-miss negatives, skill evals, skill trigger test

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- verifies [Route requests to a skill catalogue by a relevance gate](../method/route-requests-to-a-skill-catalog-by-relevance-gate.md) (`method:route-requests-to-a-skill-catalog-by-relevance-gate`)

## Linked from

- [Skill Lift (with-skill minus baseline)](skill-lift.md) (`verifier:skill-lift`) uses this
