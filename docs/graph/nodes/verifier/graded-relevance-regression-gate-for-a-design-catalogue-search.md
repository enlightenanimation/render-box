# Graded relevance regression gate for a catalogue search

Verifier · `verifier:graded-relevance-regression-gate-for-a-design-catalogue-search`

Fixture of queries with graded relevance (2 best, 1 acceptable, unlisted 0), calibration and held-out splits, hard-negative abstention across domain and stack, precision@k with missing ranks counted as misses, thresholds pinned to fingerprints.

- Also called: hard negative abstention, held-out retrieval test, precision at k, relevance fixture

## Links

- alternative to [Golden retrieval regression set](golden-retrieval-regression-set.md) (`verifier:golden-retrieval-regression-set`): adds graded judgments, a held-out split that may not be tuned on, and abstention on hard negatives
- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`)
- verifies [Generate a design system from a searchable UI catalogue with reasoning rules](../method/generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules.md) (`method:generate-a-design-system-from-a-searchable-ui-catalogue-with-reasoning-rules`)
