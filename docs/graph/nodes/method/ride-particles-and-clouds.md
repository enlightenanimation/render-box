# Windborne particles and 3D clouds tied to terrain and travel

Method · `method:ride-particles-and-clouds`

A fixed instanced pool of pollen, seeds or rain advanced through a bounded depth volume by the travel station, following terrain height, fading at wrap ends, under ray-marched cloud layers moved by wind.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/ride-particles-and-clouds/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: 3d clouds, pollen particles, rain volume

## When to use

Forward motion through particles below moving cloud layers.

## Decide

Wrap particles with positive modulo on the shared travel distance; move cloud noise by wind independently of the road.

## Inputs

Travel station, terrain sampler, cloud density noise.

## Method

Seed instances once with station, altitude, phase, size; wrap z by modulo of travel; sample terrain at the displaced position; fade near and far ends; march camera rays through a cloud layer sampling world-space density.

## Expected artifact

Particle and cloud layers in a riding scene.

## Check

Headless numeric check script; no popping at wrap edges; particles follow slopes.

## Failure clue

Particles popping at the wrap, clouds sliding with the camera.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/ride-particles-and-clouds/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:ride-particles-and-clouds provenance names 'mengto skills'

## Linked from

- [Analytic assertions for camera and parallax invariants](../verifier/analytic-camera-invariant-assertions.md) (`verifier:analytic-camera-invariant-assertions`) verifies this
