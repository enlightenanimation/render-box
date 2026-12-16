# Example: ASAP (and HumanoidVerse, BeyondMimic) `whole-body motion tracking (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/LeCAR-Lab/ASAP (MIT, as the repository declares it). Its files were not read for this package. The package is the
`loco-mujoco` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A floating-base humanoid that must stay upright inside a height band while it would track a clip.

## Ours, not the original's

the body is the Unitree H1 stand-in of the base example, not the G1; the reward is the base example's stand-in for tracking.

## Leaves out

The retargeted reference motions, the tracking rewards, the learned action correction between simulators and domain randomisation.
