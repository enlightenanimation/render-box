# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Answering from one run at one timestep.
- Measuring an impact force from soft contact and reporting it as real.
- A stride that skips the event.
- Constant `ctrl` where the question needed a controller.
- A model richer than the question, which hides the cause.
- No tolerance on the answer.

- Cloth stretching past `stretch_limit` on impact is the Jacobi solver under-converging: raise `iterations` (8 held a 12 x 12 sheet falling on a ball under 0.1 strain) before softening the preset.
- An actuator fit with the inertia free cannot tell gains from inertia: hold the inertia (from CAD) and read kp and kd per unit of it; leave one log out to see whether the delay generalises.
- A one-degree-of-freedom linkage cannot reach an arbitrary point: give `ik.coupled` targets on the coupler curve, or `assembly.mjcf`'s sweep first to see where the point can go.
