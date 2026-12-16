# Simulate headless with PyBullet DIRECT and CPU camera images

Method · `method:simulate-headless-with-pybullet-direct-and-cpu-camera-images`

Run a rigid-body or robot simulation with no window by connecting PyBullet in DIRECT mode, loading URDF or MJCF assets, stepping at a fixed rate and capturing RGB, depth and segmentation through the built-in software renderer.

- Source: https://github.com/bulletphysics/bullet3/blob/d3afe76132fc76b0f9b2359cbaef47a3766e7fbb/examples/pybullet/notebooks/HelloPyBullet.ipynb
- First published 2011-04-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/bulletphysics/bullet3)
- Also called: DIRECT mode, TinyRenderer, getCameraImage, pybullet headless

## When to use

Physics or robot shots must run on a server without a GPU or display.

## Decide

Use DIRECT plus the software renderer; switch to a GPU renderer only for speed.

## Inputs

Asset files, timestep, camera pose.

## Method

Connect in DIRECT; set gravity and timestep; load assets; step the simulation; for each frame compute view and projection matrices and request camera images from the CPU renderer; write frames and encode.

## Expected artifact

Frame sequence plus state logs.

## Check

Rerun with the same seed gives identical states; frames non-empty.

## Failure clue

GUI mode on a headless host; variable timestep breaking determinism.

## Provenance

bulletphysics/bullet3 examples/pybullet/notebooks/HelloPyBullet.ipynb, examples/TinyRenderer

## Links

- part of [Bullet Physics](../repo/bulletphysics--bullet3.md) (`repo:bulletphysics/bullet3`): method:simulate-headless-with-pybullet-direct-and-cpu-camera-images summary names 'rigid body'
- uses [mjcf](../format/mjcf.md) (`format:mjcf`): method:simulate-headless-with-pybullet-direct-and-cpu-camera-images summary names 'mjcf'
- uses [urdf](../format/urdf.md) (`format:urdf`): method:simulate-headless-with-pybullet-direct-and-cpu-camera-images summary names 'urdf'
- uses [PyBullet](../tool/pybullet.md) (`tool:pybullet`): method:simulate-headless-with-pybullet-direct-and-cpu-camera-images summary names 'pybullet'
