# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Checkpoint chosen by loss.
- Inconsistent demonstrations (two operators, two strategies) fed to a single-mode policy.
- Camera moved between data and test.
- Action normalisation differing between training and rollout.
- Training on CPU.
- 10 evaluation episodes.
- Dataset licence never read (several Open X-Embodiment members are non-commercial).
