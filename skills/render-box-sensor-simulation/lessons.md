# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- Depth returned as the z-buffer, not metres.
- Camera frame convention (MuJoCo looks along -Z; ROS optical frame along +Z).
- Noise added to the state rather than the reading.
- One noise seed for all sensors.
- IMU sampled at the physics rate and called 200 Hz.
- Accelerometer expected to read zero at rest.
