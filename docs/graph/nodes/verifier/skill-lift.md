# Skill Lift (with-skill minus baseline)

Verifier · `verifier:skill-lift`

SkillEvaluator measures whether a skill helps: keyless tier-1 structure and safety checks, then live agent runs on the same eval cases with and without the skill; the score gap is the Skill Lift.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/skillevaluator/SKILL.md
- Also called: SkillEvaluator, skill A/B, skill lift, tier3 evaluate
- 'skill a b' also names, in rank order: `verifier:skill-lift-with-and-without-the-skill`, `verifier:skill-with-without-lift`
- 'skill lift' also names, in rank order: `verifier:skill-with-without-lift`
- 'skillevaluator' also names, in rank order: `repo:nvidia/skills`, `verifier:skill-with-and-without-ablation`

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): verifier:skill-lift summary names 'skillevaluator'
- uses [Skill routing and behaviour eval cases](skill-routing-eval-cases.md) (`verifier:skill-routing-eval-cases`): read in nvidia/skills at 27b6f9cdf524: skills/skill-card-generator/evals/evals.json names 'expected skill'
