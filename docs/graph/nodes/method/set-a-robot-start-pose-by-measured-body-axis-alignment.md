# Set a robot start pose by measured body-axis alignment

Method · `method:set-a-robot-start-pose-by-measured-body-axis-alignment`

Translate a visual pose request ("fingers down") into a body-axis dot product, sweep joints within limits, and report the measured alignment before and after.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/skills/user/diagnose-joint-poses/SKILL.md
- First published 2022-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/isaac-sim/IsaacLab)
- Also called: end effector alignment, gripper orientation, initial joint pose

## When to use

A robot starts with the wrong wrist, gripper, tool or camera orientation.

## Decide

Decide from articulation state measurements, never from screenshots alone.

## Inputs

Articulation body and joint names, the requested local and world axes.

## Method

Name the body frame and axes; read actual body and joint names; measure current pose; sweep one joint at a time inside limits; pick the pose meeting the axis target while staying reachable and collision-free; patch the initial joint config; run a one-env reset smoke.

## Expected artifact

Updated initial joint positions plus a before/after dot-product report.

## Check

Dot product near target; joints inside limits; observation and action sizes unchanged.

## Failure clue

Relying on USD prim names that differ from articulation names; fixing by eye.

## Provenance

isaac-sim/IsaacLab skills/user/diagnose-joint-poses/SKILL.md

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): method:set-a-robot-start-pose-by-measured-body-axis-alignment provenance names 'isaac sim isaaclab'
