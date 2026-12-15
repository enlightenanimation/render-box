# Example: OGBench `antmaze navigate (goal reaching, without the maze)` as a Render Box environment package

Source: https://github.com/seohongpark/ogbench (MIT, as the repository declares it). Its files were not read for this package. The package is the
`isaacgymenvs` example with the changes below, so every number in it is that example's unless a line here says otherwise.
The package proof loads it, resets it and steps it 200 control steps with a reward each step; nothing was trained or scored.

## Covers

Goal reaching: the ant succeeds when its torso is within 0.5 m of a goal drawn anew for each episode, and the frozen episodes carry the goal.

## Ours, not the original's

The goal range (4 m each way), the 0.5 m bar and the shaped distance reward are ours; the ant is the base example's stand-in, not OGBench's own ant file.

## Leaves out

The maze walls, the offline datasets, the five evaluation goals of each task and the other agents (humanoid, cube, scene, puzzle).
