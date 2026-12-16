# Lessons

When a merge check fails for a reason this skill did not warn about, add one line below as a rule, its reason and the
check that taught it (for example: "Rebuild the light rig before the camera: merge.replay differed on frame 40, merge
r2"). Keep only rules that still hold, and prune the list at each release.

## Rules

- Never clear `diff3` markers by keeping both hunks: the file then holds two intents that contradict, and
  `merge.render_diff_scoped` or the replay finds it later at a higher cost.
- Rebuild a derived file on the merge branch, never on a parent: a parent's build saw only half of the merged sources.
