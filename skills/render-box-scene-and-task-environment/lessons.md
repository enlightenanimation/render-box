# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- A scene fused into one mesh: nothing can be moved.
- Objects without mass, or all at density 1000.
- Success tested on the robot's state instead of the object's.
- A predicate that is already true at reset, or can never become true.
- Resets that only move objects a few millimetres.
- Assets with unread licences mixed into a scene.
- A room generated top-down in one pass, with furniture through walls.
