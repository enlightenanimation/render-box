# Example: Humanoid-Gym `XBot-L velocity walking (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/roboterax/humanoid-gym (the repository declares no licence, so only facts are taken and nothing is copied). Its files were not read for this package. The package is the
`humanoidbench` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A humanoid under joint position targets, scored on forward speed, height and uprightness.

## Ours, not the original's

the body is the Unitree H1 stand-in of the base example, not the XBot-L; the reward is the base example's, with the command fixed at 1 m/s forward.

## Leaves out

Isaac Gym training, the gait-clock reward terms, domain randomisation and the suite's own MuJoCo transfer script.
