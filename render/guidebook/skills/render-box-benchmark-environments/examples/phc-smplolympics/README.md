# Example: PHC and SMPLOlympics `motion imitation (equivalent on MuJoCo, without the SMPL body)` as a Render Box environment package

Source: https://github.com/ZhengyiLuo/PHC (its licence file is not one the host recognises, so only facts are taken and nothing is copied). Its files were not read for this package. The package is the
`loco-mujoco` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

A floating-base humanoid that must stay upright inside a height band while it would imitate a clip.

## Ours, not the original's

the body is the Unitree H1 stand-in of the base example, not the SMPL humanoid, whose body model and motions are gated (the families table marks this suite blocked); the reward is the base example's stand-in.

## Leaves out

The SMPL body, AMASS motions, the imitation reward and its early end rule, and the SMPLOlympics sports tasks.
