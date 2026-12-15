# Example: dm_control locomotion `ant walker, run along a corridor (equivalent)` as a Render Box environment package

Source: https://github.com/google-deepmind/dm_control (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`isaacgymenvs` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

An ant on a plane rewarded for forward speed while upright, the core of the corridor-run tasks.

## Ours, not the original's

The ant is the base example's stand-in, not the walker dm_control builds in PyMJCF; rates, horizon and reward weights are the base example's.

## Leaves out

Composer arenas (corridor walls and gaps, mazes, go-to-target, soccer), the egocentric camera, the CMU humanoid and the rodent.
