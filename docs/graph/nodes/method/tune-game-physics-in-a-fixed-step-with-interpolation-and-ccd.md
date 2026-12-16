# Tune game physics in a fixed step with interpolation and CCD

Method · `method:tune-game-physics-in-a-fixed-step-with-interpolation-and-ccd`

Most bad game physics is a mismatch between fixed-rate simulation and variable-rate rendering or untuned CCD, mass, damping and layers; read current settings, simulate in the fixed step, interpolate rendering, enable CCD for fast bodies and change one knob at a time.

- Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/disciplines/physics-tuning/SKILL.md
- First published 2026-06-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/gamedev-skills/awesome-gamedev-agent-skills)
- Also called: fixed timestep, physics interpolation, physics jitter, tunnelling ccd

## When to use

Bodies jitter, tunnel through walls, stacks explode, or speed depends on frame rate.

## Decide

Forces, velocities and collision reads go in the fixed step; visuals interpolate between steps.

## Inputs

Engine project settings (tick rate, max steps, interpolation), the failing scene.

## Method

Read tick rate, max steps per frame, interpolation and solver settings. Move physics work into the fixed-step callback. Turn on interpolation for rendered bodies. Enable continuous collision for small fast bodies. Tune mass ratios, damping, restitution, solver iterations and sleeping, and set the collision layer matrix, one change at a time with a repeatable test scene.

## Expected artifact

Stable, frame-rate-independent motion in the test scene.

## Check

Same outcome at 30, 60 and 144 fps render rates; a fast projectile never passes a thin wall.

## Failure clue

Speed changing with frame rate means physics runs in the render callback.

## Provenance

https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/disciplines/physics-tuning/SKILL.md

## Links

- part of [Awesome GameDev Agent Skills](../repo/gamedev-skills--awesome-gamedev-agent-skills.md) (`repo:gamedev-skills/awesome-gamedev-agent-skills`): method:tune-game-physics-in-a-fixed-step-with-interpolation-and-ccd provenance names 'gamedev skills awesome gamedev agent skills'
- uses [godot](../tool/godot.md) (`tool:godot`): read in gamedev-skills/awesome-gamedev-agent-skills at 38c4a0267b7f: skills/disciplines/physics-tuning/SKILL.md names 'godot'
