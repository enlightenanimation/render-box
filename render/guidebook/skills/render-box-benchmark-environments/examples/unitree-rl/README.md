# Example: Unitree RL Gym `h1 velocity walking (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/unitreerobotics/unitree_rl_gym (BSD-3-Clause, as the repository declares it). Its files were not read for this package. The package is the
`humanoidbench` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

The H1 under joint position targets, scored on forward speed, height and uprightness.

## Ours, not the original's

The reward, rates and horizon are the base example's (HumanoidBench's), not this suite's configuration; the command is fixed at 1 m/s forward; which joints the suite drives is unverified.

## Leaves out

Isaac Gym training, the suite's MuJoCo and real-robot deploy scripts, the Go2, G1 and H1-2 tasks and Unitree RL Lab.
