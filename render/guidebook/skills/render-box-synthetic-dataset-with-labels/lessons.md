# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Labels from a detector.
- Too little variation (one light, one background).
- Occlusion unlabelled.
- Camera inside an object or looking at nothing (validate sampled poses).
- Class map changing between runs.
- Objects floating or interpenetrating because no physics settle was run.
- No real validation.
