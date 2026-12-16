# Example: ProtoMotions `steering (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/NVlabs/ProtoMotions (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`humanoidbench` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A humanoid under joint position targets, scored on speed along a direction, height and uprightness.

## Ours, not the original's

The command is fixed at 1 m/s along +x and the reward is the base example's; the H1 file is the base example's stand-in, not ProtoMotions' own robot file.

## Leaves out

Motion tracking and its reference motions (gated or non-commercial sets), the motion prior, the other tasks and the four simulators it trains on.
