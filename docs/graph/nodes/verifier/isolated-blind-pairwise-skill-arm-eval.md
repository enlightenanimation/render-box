# Isolated blind pairwise skill-arm evaluation

Verifier · `verifier:isolated-blind-pairwise-skill-arm-eval`

Each skill version writes from a fixed case in a cleaned workspace that exposes only its own arm; a fresh-session judge scores A and B separately on a fixed rubric with text evidence, flags overfitting, does not reward length, then states a preference consistent with the totals.

- Also called: blind ab eval, isolated judge, pairwise rubric judge, skill ab test

## Links

- alternative to [Agent skill task evals (evals.json)](agent-skill-task-evals.md) (`verifier:agent-skill-task-evals`): pairwise arms with workspace isolation and overfit flags instead of per-task expectations
- part of [drama-skills](../repo/zenstory-ai--drama-skills.md) (`repo:zenstory-ai/drama-skills`)
- verifies [Write an image-to-video prompt as frozen start, ordered actions and end state](../method/write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state.md) (`method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`)
