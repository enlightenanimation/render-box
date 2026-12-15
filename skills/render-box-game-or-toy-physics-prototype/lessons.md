# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Stepping from a draw loop, so the result depends on frame rate.
- Pixel units with gravity 9.81: everything floats. (A popular pymunk tutorial uses 981.).
- Fast small bodies through thin walls.
- Random spawns without a seed.
- Score or health drawn on the film frames.
- Tuning feel by eye with no numbers, so it cannot be reproduced.
- Expecting determinism across engine versions or wrappers.
