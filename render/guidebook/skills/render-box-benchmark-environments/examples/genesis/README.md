# Example: Genesis locomotion example `examples/locomotion, Go2 walking (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/Genesis-Embodied-AI/Genesis (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`mujoco-playground` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A 12-joint quadruped under joint position targets, scored on tracking a velocity command while upright.

## Ours, not the original's

The robot is the base example's Go1 stand-in (the Go2's joint names and ranges are unverified against it); gains, rates and reward scales are the base example's, not Genesis's.

## Leaves out

Genesis itself (the families table says it needs an engine): its batched GPU stepping, its reward scales and its manipulation examples.
