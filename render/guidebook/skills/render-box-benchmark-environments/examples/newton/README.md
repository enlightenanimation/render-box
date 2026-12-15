# Example: Newton `ant example (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/newton-physics/newton (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`isaacgymenvs` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

An ant on a plane rewarded for forward speed while upright.

## Ours, not the original's

The whole package is the base example's: that Newton's ant example loads the same nv_ant.xml is unverified, and Newton's examples step a model without a task reward.

## Leaves out

Newton's solvers on Warp (MuJoCo Warp among them), batched GPU stepping and its other example robots.
