# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- MJCF to URDF loses actuators, tendons and loops without saying so.
- `package://` paths wrong.
- Controller YAML naming joints the URDF lacks.
- Quaternion order (MuJoCo w x y z; ROS x y z w).
- Camera optical frame.
- Time written in steps, not nanoseconds.
- A dataset whose `fps` disagrees with its timestamps.
