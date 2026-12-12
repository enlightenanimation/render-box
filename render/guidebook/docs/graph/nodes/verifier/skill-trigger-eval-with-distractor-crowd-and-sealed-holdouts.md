# Skill-trigger eval with a distractor crowd and sealed holdouts

Verifier · `verifier:skill-trigger-eval-with-distractor-crowd-and-sealed-holdouts`

Scores whether an agent invokes one skill exactly when it should, among about forty plausible distractor skills, on small staged repos split train/val/test, with fresh holdout sets read once and never tuned on, and no test tells in names.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/cli/evals/dial-skill/README.md
- Also called: dial skill eval, holdout, skill eval, skill triggering benchmark
- 'skill eval' also names, in rank order: `verifier:review-skill-regression-eval-from-inverted-historical-fixes`, `verifier:skill-lift-with-and-without-the-skill`, `verifier:written-expectations-film-evals`, `verifier:skill-with-without-lift`, `method:benchmark-a-skill-as-prompt-pack-and-in-the-real-harness`

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): read in autonomous-ai/openharness at 3a347819fc7c: cli/evals/dial-skill/.gitignore, cli/evals/dial-skill/README.md, cli/evals/dial-skill/agents.spec.ts and 7 more
- verifies [Measure skill text against need and no-need scenarios](../method/measure-skill-text-against-need-and-no-need-scenarios.md) (`method:measure-skill-text-against-need-and-no-need-scenarios`): method:measure-skill-text-against-need-and-no-need-scenarios decision names 'holdout'
