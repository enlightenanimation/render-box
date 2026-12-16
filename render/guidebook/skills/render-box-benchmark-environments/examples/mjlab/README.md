# Example: mjlab `velocity tracking on flat ground, Unitree Go1 (equivalent)` as a Render Box environment package

Source: https://github.com/mujocolab/mjlab (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`mujoco-playground` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

The Go1 under joint position targets on flat ground, scored on tracking a velocity command while upright.

## Ours, not the original's

Gains, rates, horizon and reward scales are the base example's (MuJoCo Playground's), not mjlab's own task configuration.

## Leaves out

MuJoCo Warp's batched stepping, mjlab's managers (observation, reward, event and curriculum terms) and its G1 tracking task.
