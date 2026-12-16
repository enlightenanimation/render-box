# Example: MuJoCo MPC `Cartpole` as a Render Box environment package

Source: https://github.com/google-deepmind/mujoco_mpc (Apache-2.0, as the repository declares it). Its files were not read for this package. The package is the
`dm-control-suite` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

The cart-pole swing-up: pole upright, cart centred, small velocity and small control, each as a bounded term.

## Ours, not the original's

The model and the terms are the base example's (dm_control's cartpole); MuJoCo MPC ships its own task file, unverified against it, and states the task as cost residuals for a planner, not as a reward.

## Leaves out

The planners (iLQG, gradient descent, sampling) and every other task (quadruped, humanoid, hand, and the rest).
