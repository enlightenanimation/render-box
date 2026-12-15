# Example: TD-MPC2 multi-task suite `cartpole-swingup (one task of MT30)` as a Render Box environment package

Source: https://github.com/nicklashansen/tdmpc2 (MIT, as the repository declares it). Its files were not read for this package. The package is the
`dm-control-suite` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

One task of the set, whole: dm_control's cart-pole swing-up as the base example states it.

## Ours, not the original's

Nothing beyond the base example; that MT30 uses this task unchanged is unverified.

## Leaves out

The other tasks of MT30 and MT80 (dm_control, Meta-World, ManiSkill2, MyoSuite), the padding of actions and observations to one width, task embeddings and the offline data.
