# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Sizing on static torque only (acceleration can double it).
- Forgetting the gearbox's own inertia and efficiency.
- Peak judged against stall torque.
- Position actuators with no force limit, so any motor "works".
- Friction ignored on a lead screw (self-locking changes the answer).
- A rigid-body run used to say a printed arm will not break.
