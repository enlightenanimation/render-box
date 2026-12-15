# Solve inverse kinematics on a URDF chain with an active-link mask

Method · `method:solve-inverse-kinematics-on-a-urdf-chain-with-an-active-link-mask`

Load a kinematic chain from URDF (or MJCF, BVH, DH parameters), mark fixed links inactive with a mask, and solve position and optional orientation targets numerically, checking the result with forward kinematics.

- Source: https://github.com/phylliade/ikpy/blob/70d1cf9503e9198526b67c3fb35a5e62ed6c89bc/README.md
- First published 2015-09-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/Phylliade/ikpy)
- Also called: active links mask, ikpy, urdf inverse kinematics
- 'ikpy' also names, in rank order: `repo:phylliade/ikpy`

## When to use

Posing a robot arm or rig end effector at a target in code.

## Decide

Mask fixed base and tip links as inactive; give orientation only on the axes you care about.

## Inputs

URDF, MJCF or BVH file, base element, target position and orientation.

## Method

Build the chain from the file; set the active links mask; call inverse kinematics with target and initial position; run forward kinematics on the result; compare with the target; plot if needed.

## Expected artifact

Joint angle vector for the chain.

## Check

Forward kinematics of the result lands within tolerance of the target.

## Failure clue

Warnings about fixed links counted as active; unreachable targets silently return a near pose.

## Provenance

phylliade/ikpy doc/, tutorials/Quickstart.ipynb

## Links

- part of [ikpy](../repo/phylliade--ikpy.md) (`repo:phylliade/ikpy`): method:solve-inverse-kinematics-on-a-urdf-chain-with-an-active-link-mask provenance names 'phylliade ikpy'
- uses [BVH](../format/bvh.md) (`format:bvh`): method:solve-inverse-kinematics-on-a-urdf-chain-with-an-active-link-mask summary names 'bvh'
- uses [mjcf](../format/mjcf.md) (`format:mjcf`): method:solve-inverse-kinematics-on-a-urdf-chain-with-an-active-link-mask summary names 'mjcf'
- uses [urdf](../format/urdf.md) (`format:urdf`): method:solve-inverse-kinematics-on-a-urdf-chain-with-an-active-link-mask summary names 'urdf'
