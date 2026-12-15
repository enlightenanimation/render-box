# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Scale (mm as m).
- Inertia from a bad mesh.
- Actuators missing after URDF import (URDF has none).
- Mimic and loop joints dropped.
- Visual mesh used as collision.
- Package paths (`package://`) left unresolved.
- A licence assumed for a model folder.
