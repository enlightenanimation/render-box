# Example: Extreme Parkour `parkour terrain traversal (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/chengxuxin/extreme-parkour (its licence file is not one the host recognises, so only facts are taken and nothing is copied). Its files were not read for this package. The package is the
`legged-gym` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

The Go1 on generated terrain under joint position targets, scored on forward speed while upright.

## Ours, not the original's

The terrain is the base example's generator (slopes, stairs, noise), not the parkour course; the reward and the fixed 0.5 m/s command are the base example's.

## Leaves out

Gaps, hurdles and tilted ramps, the depth-camera policy, heading goals between waypoints and teacher to student distillation.
