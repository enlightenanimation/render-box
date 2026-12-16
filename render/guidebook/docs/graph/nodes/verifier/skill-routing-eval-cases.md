# Skill routing and behaviour eval cases

Verifier · `verifier:skill-routing-eval-cases`

Per-skill evals.json: each case is a user prompt, the skill that should load, an expected outcome and checkable assertions, with near-miss prompts that must route elsewhere; run with and without the skill.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/plugins/nvidia-nvflare/skills/nvflare-fed-stats/evals/evals.json
- Also called: evals.json, expected_skill, near-miss negatives, skill evals, skill trigger test
- 'evals json' also names, in rank order: `verifier:agent-skill-task-evals`, `verifier:per-skill-output-evals-with-assertion-lists`, `verifier:skill-eval-assertions`
- 'skill evals' also names, in rank order: `verifier:blender-image-to-3d-eval-prompts`, `verifier:per-skill-output-evals-with-assertion-lists`, `verifier:skill-eval-assertions`

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): verifier:skill-routing-eval-cases locator names 'nvidia skills'
- verifies [Route requests to a skill catalogue by a relevance gate](../method/route-requests-to-a-skill-catalog-by-relevance-gate.md) (`method:route-requests-to-a-skill-catalog-by-relevance-gate`): read in nvidia/skills at 27b6f9cdf524: skills/i4h-workflow-dataset-convert/evals/evals.json

## Linked from

- [Skill Lift (with-skill minus baseline)](skill-lift.md) (`verifier:skill-lift`) uses this
