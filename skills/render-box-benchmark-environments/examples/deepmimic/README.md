# Example: DeepMimic `humanoid3d walk (equivalent on MuJoCo)` as a Render Box environment package

Source: https://github.com/xbpeng/DeepMimic (MIT, as the repository declares it). Its files were not read for this package. The package is the
`loco-mujoco` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A floating-base humanoid that must stay upright inside a height band: the part of an imitation task the form scores without the clip.

## Ours, not the original's

the body is the Unitree H1 stand-in of the base example, not DeepMimic's humanoid, whose character file is Bullet's own; the reward is the base example's stand-in for tracking.

## Leaves out

The reference clips, the imitation reward, starts drawn from the clip, the end rule on ground contact and the stable PD controller.
